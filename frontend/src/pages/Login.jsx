import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import './Login.css'

function Login() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [email, setEmail] = useState('')
  const [isRegister, setIsRegister] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const { login, register } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    const action = isRegister ? 'REGISTER' : 'LOGIN'
    console.log(`[${action}] ========== FORM SUBMISSION ==========`)
    console.log(`[${action}] Mode: ${isRegister ? 'Registration' : 'Login'}`)
    console.log(`[${action}] Username:`, username)
    if (isRegister) {
      console.log(`[${action}] Email:`, email)
    }
    console.log(`[${action}] Password length:`, password?.length || 0, 'characters')

    try {
      let result
      if (isRegister) {
        if (!email) {
          console.error(`[${action}] ❌ Validation error: Email is required`)
          setError('Email is required for registration')
          setLoading(false)
          return
        }
        console.log(`[${action}] Calling register function...`)
        result = await register(username, email, password)
      } else {
        console.log(`[${action}] Calling login function...`)
        result = await login(username, password)
      }

      console.log(`[${action}] Result received:`, result)
      if (result && result.success) {
        console.log(`[${action}] ✓ Success! Navigating to home page...`)
        navigate('/')
      } else if (result) {
        console.error(`[${action}] ❌ Failed with error:`, result.error)
        setError(result.error || 'Authentication failed')
      } else {
        // If result is undefined/null, there was an error
        console.error(`[${action}] ❌ Failed: Result is null/undefined`)
        setError('Authentication failed. Please try again.')
      }
    } catch (err) {
      // Log the full error for debugging
      console.error(`[${action}] ❌ ========== EXCEPTION CAUGHT ==========`)
      console.error(`[${action}] Exception type:`, err.constructor.name)
      console.error(`[${action}] Exception message:`, err.message)
      console.error(`[${action}] Full exception:`, err)
      console.error(`[${action}] Error response:`, err.response)
      console.error(`[${action}] Error details:`, err.response?.data)
      console.error(`[${action}] =========================================`)
      
      // Try to extract error message from various sources
      let errorMsg = 'An unexpected error occurred'
      if (err.response?.data) {
        if (typeof err.response.data.detail === 'string') {
          errorMsg = err.response.data.detail
        } else if (Array.isArray(err.response.data.detail)) {
          errorMsg = err.response.data.detail.map(e => {
            if (typeof e === 'string') return e
            return e.msg || JSON.stringify(e)
          }).join(', ')
        } else if (err.response.data.message) {
          errorMsg = err.response.data.message
        }
      } else if (err.message) {
        errorMsg = err.message
      }
      
      console.error(`[${action}] Extracted error message:`, errorMsg)
      setError(errorMsg)
    } finally {
      setLoading(false)
      console.log(`[${action}] Form submission completed (loading set to false)`)
    }
  }

  return (
    <div className="login-container">
      <div className="login-card">
        <h1>{isRegister ? 'Register' : 'Login'}</h1>
        {error && <div className="error-message">{error}</div>}
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>
          {isRegister && (
            <div className="form-group">
              <label htmlFor="email">Email</label>
              <input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
          )}
          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              minLength={6}
            />
            {isRegister && (
              <div className="password-requirements">
                <small>Password must:</small>
                <ul>
                  <li>Be at least 6 characters long</li>
                  <li>Contain at least one number</li>
                  <li>Contain at least one special character (!@#$%^&amp;*()_+-=[]{}|;:,.&lt;&gt;?)</li>
                </ul>
              </div>
            )}
          </div>
          <button type="submit" disabled={loading} className="submit-button">
            {loading ? 'Loading...' : isRegister ? 'Register' : 'Login'}
          </button>
        </form>
        <div className="toggle-form">
          <button
            type="button"
            onClick={() => {
              setIsRegister(!isRegister)
              setError('')
            }}
            className="link-button"
          >
            {isRegister
              ? 'Already have an account? Login'
              : "Don't have an account? Register"}
          </button>
        </div>
      </div>
    </div>
  )
}

export default Login

