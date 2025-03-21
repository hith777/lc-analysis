import React, { createContext, useState, useContext, useEffect } from 'react'
import { authAPI } from '../services/api'
import api from '../services/api'

const AuthContext = createContext(null)

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [isAuthenticated, setIsAuthenticated] = useState(false)

  useEffect(() => {
    // Check if user is logged in on mount and validate token
    const checkAuth = async () => {
      const token = localStorage.getItem('token')
      if (token) {
        // Token exists, set as authenticated
        // If token is invalid, the API interceptor will clear it on the next request
        setIsAuthenticated(true)
        // Try to get username from token (basic check)
        // In a real app, you'd call /auth/me to validate and get user info
        try {
          // Decode JWT token to get username (basic validation)
          const payload = JSON.parse(atob(token.split('.')[1]))
          if (payload.sub && payload.exp && payload.exp * 1000 > Date.now()) {
            setUser({ username: payload.sub })
            setIsAuthenticated(true)
          } else {
            // Token expired
            localStorage.removeItem('token')
            setIsAuthenticated(false)
            setUser(null)
          }
        } catch (error) {
          // Invalid token format, clear it
          console.error('Invalid token format:', error)
          localStorage.removeItem('token')
          setIsAuthenticated(false)
          setUser(null)
        }
      } else {
        setIsAuthenticated(false)
        setUser(null)
      }
      setLoading(false)
    }

    checkAuth()

    // Listen for storage changes (e.g., when token is cleared by interceptor)
    const handleStorageChange = (e) => {
      if (e.key === 'token') {
        setIsAuthenticated(!!e.newValue)
        if (!e.newValue) {
          setUser(null)
        }
      }
    }

    window.addEventListener('storage', handleStorageChange)

    // Also listen for custom event from API interceptor
    const handleTokenRemoved = () => {
      setIsAuthenticated(false)
      setUser(null)
    }
    window.addEventListener('tokenRemoved', handleTokenRemoved)

    return () => {
      window.removeEventListener('storage', handleStorageChange)
      window.removeEventListener('tokenRemoved', handleTokenRemoved)
    }
  }, [])

  const login = async (username, password) => {
    console.log('[LOGIN] ========== LOGIN ATTEMPT (FRONTEND) ==========')
    console.log('[LOGIN] Username:', username)
    console.log('[LOGIN] Password length:', password?.length || 0, 'characters')
    
    try {
      console.log('[LOGIN] Calling authAPI.login...')
      const response = await authAPI.login(username, password)
      console.log('[LOGIN] API Response received:', response ? 'Success' : 'Failed')
      console.log('[LOGIN] Response data:', response)
      
      if (response && response.access_token) {
        console.log('[LOGIN] ✓ Access token received')
        console.log('[LOGIN] Token prefix:', response.access_token.substring(0, 20) + '...')
        setIsAuthenticated(true)
        setUser({ username }) // In real app, fetch user data
        console.log('[LOGIN] ========== LOGIN SUCCESS ==========')
        return { success: true, data: response }
      }
      
      console.error('[LOGIN] ❌ ERROR: No access token in response')
      return {
        success: false,
        error: 'Login failed: No access token received',
      }
    } catch (error) {
      setIsAuthenticated(false)
      console.error('[LOGIN] ❌ ========== LOGIN ERROR ==========')
      console.error('[LOGIN] Error type:', error.constructor.name)
      console.error('[LOGIN] Error message:', error.message)
      console.error('[LOGIN] Full error object:', error)
      
      if (error.response) {
        console.error('[LOGIN] Response status:', error.response.status)
        console.error('[LOGIN] Response status text:', error.response.statusText)
        console.error('[LOGIN] Response headers:', error.response.headers)
        console.error('[LOGIN] Response data:', error.response.data)
      } else if (error.request) {
        console.error('[LOGIN] Request was made but no response received')
        console.error('[LOGIN] Request:', error.request)
      } else {
        console.error('[LOGIN] Error setting up request:', error.message)
      }
      
      // Extract error message
      let errorMessage = 'Login failed'
      if (error.response?.data) {
        if (typeof error.response.data.detail === 'string') {
          errorMessage = error.response.data.detail
        } else if (error.response.data.message) {
          errorMessage = error.response.data.message
        } else if (Array.isArray(error.response.data.detail)) {
          errorMessage = error.response.data.detail.map(err => {
            if (typeof err === 'string') return err
            return err.msg || JSON.stringify(err)
          }).join(', ')
        }
      } else if (error.message) {
        errorMessage = error.message
      }
      
      console.error('[LOGIN] Extracted error message:', errorMessage)
      console.error('[LOGIN] ==========================================')
      
      return {
        success: false,
        error: errorMessage,
      }
    }
  }

  const register = async (username, email, password) => {
    console.log('[REGISTER] ========== REGISTRATION ATTEMPT (FRONTEND) ==========')
    console.log('[REGISTER] Username:', username)
    console.log('[REGISTER] Email:', email)
    console.log('[REGISTER] Password length:', password?.length || 0, 'characters')
    
    try {
      console.log('[REGISTER] Step 1: Calling authAPI.register...')
      const response = await authAPI.register(username, email, password)
      console.log('[REGISTER] API Response received:', response ? 'Success' : 'Failed')
      console.log('[REGISTER] Response data:', response)
      
      // Check if registration was successful (response should have user data)
      if (response && (response.id || response.username)) {
        console.log('[REGISTER] ✓ Registration successful')
        console.log('[REGISTER] User ID:', response.id)
        console.log('[REGISTER] Username:', response.username)
        console.log('[REGISTER] Email:', response.email)
        
        // Auto-login after successful registration
        console.log('[REGISTER] Step 2: Attempting auto-login...')
        try {
          const loginResponse = await authAPI.login(username, password)
          if (loginResponse && loginResponse.access_token) {
            console.log('[REGISTER] ✓ Auto-login successful')
            setIsAuthenticated(true)
            setUser({ username })
            console.log('[REGISTER] ========== REGISTRATION & LOGIN SUCCESS ==========')
            return { success: true, data: loginResponse }
          } else {
            console.error('[REGISTER] ❌ Auto-login failed: No access token')
            return {
              success: false,
              error: 'Registration succeeded but automatic login failed. Please try logging in manually.',
            }
          }
        } catch (loginError) {
          // Registration succeeded but login failed
          console.error('[REGISTER] ❌ ========== AUTO-LOGIN ERROR ==========')
          console.error('[REGISTER] Registration succeeded but login failed')
          console.error('[REGISTER] Login error type:', loginError.constructor.name)
          console.error('[REGISTER] Login error message:', loginError.message)
          console.error('[REGISTER] Login error response:', loginError.response)
          console.error('[REGISTER] =============================================')
          return {
            success: false,
            error: 'Registration succeeded but automatic login failed. Please try logging in manually.',
          }
        }
      }
      
      console.log('[REGISTER] ✓ Registration completed (no auto-login attempted)')
      return { success: true, data: response }
    } catch (error) {
      setIsAuthenticated(false)
      console.error('[REGISTER] ❌ ========== REGISTRATION ERROR ==========')
      console.error('[REGISTER] Error type:', error.constructor.name)
      console.error('[REGISTER] Error message:', error.message)
      console.error('[REGISTER] Full error object:', error)
      
      if (error.response) {
        console.error('[REGISTER] Response status:', error.response.status)
        console.error('[REGISTER] Response status text:', error.response.statusText)
        console.error('[REGISTER] Response headers:', error.response.headers)
        console.error('[REGISTER] Response data:', error.response.data)
      } else if (error.request) {
        console.error('[REGISTER] Request was made but no response received')
        console.error('[REGISTER] Request:', error.request)
      } else {
        console.error('[REGISTER] Error setting up request:', error.message)
      }
      
      // Extract error message from response
      let errorMessage = 'Registration failed'
      
      if (error.response?.data) {
        // Handle validation errors (array format)
        if (Array.isArray(error.response.data.detail)) {
          errorMessage = error.response.data.detail.map(err => {
            if (typeof err === 'string') return err
            return err.msg || JSON.stringify(err)
          }).join(', ')
        } else if (error.response.data.detail) {
          errorMessage = error.response.data.detail
        } else if (error.response.data.message) {
          errorMessage = error.response.data.message
        }
      } else if (error.message) {
        errorMessage = error.message
      }
      
      console.error('[REGISTER] Extracted error message:', errorMessage)
      console.error('[REGISTER] ==========================================')
      
      return {
        success: false,
        error: errorMessage,
      }
    }
  }

  const logout = () => {
    authAPI.logout()
    setIsAuthenticated(false)
    setUser(null)
  }

  const value = {
    user,
    isAuthenticated,
    loading,
    login,
    register,
    logout,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

