import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { apiClient } from '../api/client'

// Helper function to safely extract error message
const getErrorMessage = (error) => {
  console.log('[Error Handler] Processing error:', error)
  
  // If error is a string, return it
  if (typeof error === 'string') {
    return error
  }
  
  // If it's an axios error with response data
  if (error.response?.data) {
    const data = error.response.data
    console.log('[Error Handler] Response data:', data)
    
    // Try to extract detail (from exception handler)
    if (typeof data.detail === 'string') {
      return data.detail
    }
    
    // Try message field
    if (typeof data.message === 'string') {
      return data.message
    }
    
    // If it's an object, stringify it for debugging
    if (typeof data === 'object') {
      return JSON.stringify(data)
    }
  }
  
  // Fallback to error message
  if (typeof error.message === 'string') {
    return error.message
  }
  
  return 'An error occurred'
}

export const useAuthStore = create(
  persist(
    (set, get) => ({
      token: null,
      user: null,
      isAuthenticated: false,
      isLoading: false,

      // Register user
      register: async (email, password, firstName, lastName) => {
        set({ isLoading: true })
        console.log('[AuthStore] Registering:', email)
        try {
          const response = await apiClient.post('/api/auth/register', {
            email: email.trim(),
            password: password.trim(),
            first_name: firstName.trim(),
            last_name: lastName.trim(),
          })
          
          const token = response.data.access_token
          localStorage.setItem('auth_token', token)
          
          set({ 
            token, 
            isAuthenticated: true,
            isLoading: false,
            user: {
              email: email,
              first_name: firstName || 'User',
              last_name: lastName || 'Account',
            }
          })
          
          try {
            await get().fetchUser()
          } catch (e) {
            console.log('Could not fetch user info')
          }
          return { success: true }
        } catch (error) {
          console.error('[AuthStore] Registration error:', error.response?.data || error.message)
          set({ isLoading: false })
          const errorMessage = getErrorMessage(error)
          return { 
            success: false, 
            error: errorMessage
          }
        }
      },

      // Login user
      login: async (email, password) => {
        set({ isLoading: true })
        console.log('[AuthStore] Logging in:', email)
        try {
          const response = await apiClient.post('/api/auth/login', {
            email: email.trim(),
            password: password.trim(),
          })
          
          const token = response.data.access_token
          localStorage.setItem('auth_token', token)
          
          set({ 
            token, 
            isAuthenticated: true,
            isLoading: false 
          })
          
          try {
            await get().fetchUser()
          } catch (e) {
            console.log('Could not fetch user info')
          }
          return { success: true }
        } catch (error) {
          console.error('[AuthStore] Login error:', error.response?.data || error.message)
          set({ isLoading: false })
          const errorMessage = getErrorMessage(error)
          return { 
            success: false, 
            error: errorMessage
          }
        }
      },

      // Fetch current user
      fetchUser: async () => {
        try {
          const response = await apiClient.get('/api/auth/me')
          set({ user: response.data })
          return { success: true }
        } catch (error) {
          console.error('Failed to fetch user:', error)
          return { success: false }
        }
      },

      // Check if user is authenticated
      checkAuth: async () => {
        console.log('[AuthStore] Checking authentication...')
        const token = localStorage.getItem('auth_token')
        console.log('[AuthStore] Token from localStorage:', token ? 'found' : 'not found')
        if (token) {
          set({ token, isAuthenticated: true })
          await get().fetchUser()
        }
        console.log('[AuthStore] Auth check completed')
      },

      // Logout user
      logout: async () => {
        try {
          await apiClient.post('/api/auth/logout')
        } catch (error) {
          console.error('Logout error:', error)
        }
        set({ 
          token: null, 
          user: null, 
          isAuthenticated: false 
        })
        localStorage.removeItem('auth_token')
      },
    }),
    {
      name: 'auth-store',
      partialize: (state) => ({ token: state.token }),
      onRehydrateStorage: () => (state) => {
        if (state?.token) {
          state.isAuthenticated = true
        }
      },
    }
  )
)
