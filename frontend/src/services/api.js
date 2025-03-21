import axios from 'axios'

// Use localhost:8000 directly since Vite proxy isn't working reliably
// This works because backend port 8000 is exposed to the host machine
const API_BASE_URL = 'http://localhost:8000/api'

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token and log requests
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    
    // Allow absolute URLs (we're using http://localhost:8000/api now)
    // Only fix if we see backend:8000 (Docker service name that won't work in browser)
    if (config.baseURL && config.baseURL.includes('backend:8000')) {
      config.baseURL = 'http://localhost:8000/api'
    }
    
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Log all errors for debugging - check what URL axios actually used
    console.error('[API] API Error:', {
      status: error.response?.status,
      statusText: error.response?.statusText,
      data: error.response?.data,
      message: error.message,
      url: error.config?.url,
      baseURL: error.config?.baseURL,
      method: error.config?.method,
      fullURL: error.config?.baseURL && error.config?.url 
        ? error.config.baseURL + error.config.url 
        : error.config?.url,
      requestURL: error.request?.responseURL || error.request?.url,
    })
    
    // Check if the error shows backend:8000
    const errorString = JSON.stringify(error.config || {})
    if (errorString.includes('backend:8000')) {
      console.error('[API] CRITICAL: Error config contains backend:8000!')
      console.error('[API] Full error config:', error.config)
    }
    
    if (error.response?.status === 401) {
      // Unauthorized - clear token and notify AuthContext
      localStorage.removeItem('token')
      // Dispatch custom event to notify AuthContext
      window.dispatchEvent(new Event('tokenRemoved'))
      // Only redirect if we're not already on the login page
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

// Auth API
export const authAPI = {
  register: async (username, email, password) => {
    console.log('[API] Making POST request to /auth/register')
    console.log('[API] Request payload:', { username, email, passwordLength: password?.length || 0 })
    try {
      const response = await api.post('/auth/register', {
        username,
        email,
        password,
      })
      console.log('[API] Register response status:', response.status)
      console.log('[API] Register response data:', response.data)
      return response.data
    } catch (error) {
      console.error('[API] Register request failed')
      console.error('[API] Error:', error)
      throw error // Re-throw to let the caller handle it
    }
  },

  login: async (username, password) => {
    console.log('[API] Making POST request to /auth/login')
    console.log('[API] Request data:', { username, passwordLength: password?.length || 0 })
    const formData = new FormData()
    formData.append('username', username)
    formData.append('password', password)

    try {
      const response = await api.post('/auth/login', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      
      console.log('[API] Login response status:', response.status)
      console.log('[API] Login response data:', response.data)
      
      if (response.data.access_token) {
        localStorage.setItem('token', response.data.access_token)
        console.log('[API] Token stored in localStorage')
        return response.data
      }
      
      console.warn('[API] No access_token in login response')
      throw new Error('No access token in response')
    } catch (error) {
      console.error('[API] Login request failed')
      console.error('[API] Error:', error)
      throw error // Re-throw to let the caller handle it
    }
  },

  logout: () => {
    localStorage.removeItem('token')
  },

  getCurrentUser: () => {
    // This would require a /auth/me endpoint
    // For now, return token from localStorage
    return localStorage.getItem('token')
  },
}

// Problems API
export const problemsAPI = {
  getAll: async (params = {}) => {
    const response = await api.get('/problems', { params })
    return response.data
  },

  getById: async (id) => {
    const response = await api.get(`/problems/${id}`)
    return response.data
  },

  create: async (problemData) => {
    const response = await api.post('/problems', problemData)
    return response.data
  },
}

// Solutions API
export const solutionsAPI = {
  submit: async (solutionData) => {
    const response = await api.post('/solutions/', solutionData)
    return response.data
  },

  getAll: async (params = {}) => {
    const response = await api.get('/solutions', { params })
    return response.data
  },

  getById: async (id) => {
    const response = await api.get(`/solutions/${id}`)
    return response.data
  },
}

// Analysis API
export const analysisAPI = {
  getPatterns: async () => {
    const response = await api.get('/analysis/patterns')
    return response.data
  },

  getConceptGaps: async () => {
    const response = await api.get('/analysis/concept-gaps')
    return response.data
  },

  getPerformance: async () => {
    const response = await api.get('/analysis/performance')
    return response.data
  },

  getExplanation: async (solutionId) => {
    const response = await api.get(`/analysis/explanations/${solutionId}`)
    return response.data
  },
}

export default api

