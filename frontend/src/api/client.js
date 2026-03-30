import axios from 'axios'

// Get backend URL from environment variable or use default
const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

console.log('[API Client] Backend URL:', backendUrl)

export const apiClient = axios.create({
  baseURL: backendUrl,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add token to requests
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  
  const url = config.baseURL + config.url
  console.log(`[API] ${config.method.toUpperCase()} ${url}`)
  
  return config
})

// Handle responses
apiClient.interceptors.response.use(
  (response) => {
    console.log(`[API] ✓ ${response.status}`, response.config.url)
    return response
  },
  (error) => {
    const url = error.config?.url || 'unknown'
    const method = error.config?.method?.toUpperCase() || 'unknown'
    
    if (error.response) {
      console.error(`[API] ✗ ${error.response.status} ${method} ${url}`)
      console.error('[API] Response:', error.response.data)
    } else {
      console.error(`[API] ✗ Error ${method} ${url}:`, error.message)
    }
    
    if (error.response?.status === 401) {
      console.log('[API] Unauthorized - redirecting to login')
      localStorage.removeItem('auth_token')
      window.location.href = '/login'
    }
    
    return Promise.reject(error)
  }
)
