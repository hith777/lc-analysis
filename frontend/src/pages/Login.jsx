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

    try {
      let result
      if (isRegister) {
        if (!email) {
          setError('Email is required for registration')
          setLoading(false)
          return
        }
        result = await register(username, email, password)
      } else {
        result = await login(username, password)
      }

      if (result && result.success) {
        navigate('/')
      } else {
        setError(result?.error || 'Authentication failed')
      }
    } catch (err) {
      // Log the full error for debugging
      console.error('Login/Register error:', err)
      console.error('Error response:', err.response)
      console.error('Error details:', err.response?.data)
      
      // Try to extract error message from various sources
      const errorMsg = err.response?.data?.detail || 
                       err.response?.data?.message || 
                       err.message || 
                       'An unexpected error occurred'
      setError(errorMsg)
    } finally {
      setLoading(false)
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

