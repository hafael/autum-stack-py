import axios from 'axios'
import { getLocale } from '../i18n'
import { logger } from './logger'

const baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Interceptor para adicionar o token JWT e o idioma em cada requisição
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  config.headers['Accept-Language'] = getLocale()
  return config
})

let refreshPromise: Promise<string | null> | null = null

async function refreshAccessToken(): Promise<string | null> {
  const refreshToken = localStorage.getItem('refresh_token')
  if (!refreshToken) return null

  try {
    const response = await axios.post(`${baseURL}/auth/refresh`, {
      refresh_token: refreshToken
    })
    const newToken: string = response.data.access_token
    const newRefresh: string | undefined = response.data.refresh_token
    localStorage.setItem('token', newToken)
    if (newRefresh) {
      localStorage.setItem('refresh_token', newRefresh)
    }
    return newToken
  } catch {
    return null
  }
}

// Interceptor para lidar com expiração de sessão (401) e refresh automático
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    const url = originalRequest?.url || ''
    const isAuthEndpoint =
      url.includes('/auth/login') ||
      url.includes('/auth/refresh') ||
      url.includes('/auth/logout')

    if (error.response?.status === 401 && !originalRequest?._retry && !isAuthEndpoint) {
      originalRequest._retry = true
      if (!refreshPromise) {
        refreshPromise = refreshAccessToken().finally(() => {
          refreshPromise = null
        })
      }
      const newToken = await refreshPromise
      if (newToken) {
        originalRequest.headers.Authorization = `Bearer ${newToken}`
        return api(originalRequest)
      }

      localStorage.removeItem('token')
      localStorage.removeItem('refresh_token')
      if (window.location.pathname !== '/' && !window.location.pathname.includes('/login')) {
        window.location.href = '/login?expired=true'
      }
    }

    const status = error.response?.status
    if (!url.includes('/logs/frontend')) {
      if (!status || status >= 500) {
        logger.error(`API request failed: ${originalRequest?.method?.toUpperCase() || 'GET'} ${url}`, {
          status: status ?? 'NETWORK_ERROR',
          detail: error.response?.data?.detail,
        })
      } else if (status >= 400 && status !== 401) {
        logger.warning(`API client error (${status}): ${originalRequest?.method?.toUpperCase() || 'GET'} ${url}`, {
          status,
        })
      }
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  forgotPassword: (email: string) => api.post('/auth/forgot-password', { email }),
  resetPassword: (data: any) => api.post('/auth/reset-password', data),
  verifyEmail: (token: string) => api.get(`/auth/verify-email?token=${encodeURIComponent(token)}`),
  resendVerification: (email: string) => api.post('/auth/resend-verification', { email })
}

export default api
