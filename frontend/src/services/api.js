import axios from 'axios'

const API_BASE_URL = '/api'

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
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
    // Log all errors for debugging
    console.error('API Error:', {
      status: error.response?.status,
      statusText: error.response?.statusText,
      data: error.response?.data,
      message: error.message,
      url: error.config?.url
    })
    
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
    const response = await api.post('/auth/register', {
      username,
      email,
      password,
    })
    return response.data
  },

  login: async (username, password) => {
    const formData = new FormData()
    formData.append('username', username)
    formData.append('password', password)

    const response = await api.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    
    if (response.data.access_token) {
      localStorage.setItem('token', response.data.access_token)
      return response.data
    }
    
    throw new Error('No access token in response')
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
    const response = await api.post('/solutions', solutionData)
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

