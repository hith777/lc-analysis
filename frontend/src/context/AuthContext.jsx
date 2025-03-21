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
    // Check if user is logged in on mount
    const checkAuth = () => {
      const token = localStorage.getItem('token')
      setIsAuthenticated(!!token)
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
    try {
      const response = await authAPI.login(username, password)
      if (response.access_token) {
        setIsAuthenticated(true)
        setUser({ username }) // In real app, fetch user data
      }
      return { success: true, data: response }
    } catch (error) {
      setIsAuthenticated(false)
      return {
        success: false,
        error: error.response?.data?.detail || 'Login failed',
      }
    }
  }

  const register = async (username, email, password) => {
    try {
      const response = await authAPI.register(username, email, password)
      // Auto-login after registration
      const loginResponse = await authAPI.login(username, password)
      if (loginResponse.access_token) {
        setIsAuthenticated(true)
        setUser({ username })
      }
      return { success: true, data: loginResponse }
    } catch (error) {
      setIsAuthenticated(false)
      // Log the full error for debugging
      console.error('Registration error:', error)
      console.error('Error response:', error.response)
      console.error('Error response data:', error.response?.data)
      
      // Extract error message from response
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          'Registration failed'
      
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

