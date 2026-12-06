import axios, { type AxiosInstance } from 'axios'
import { getLocale as defaultGetLocale } from '../i18n'

export interface ApiClientOptions {
  baseURL?: string
  csrfCookieName?: string
  csrfHeaderName?: string
  tokenStorageKey?: string
  refreshEndpoint?: string
  getLocale?: () => string
  onSessionExpired?: () => void
  onError?: (info: {
    status?: number
    method: string
    url: string
    detail?: unknown
  }) => void
}

function escapeRegExp(str: string): string {
  return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

export function createApiClient(options: ApiClientOptions = {}) {
  const baseURL = (options.baseURL ?? 'http://localhost:8000').replace(/\/$/, '')
  const csrfCookieName = options.csrfCookieName ?? 'autum_csrf_token'
  const csrfHeaderName = options.csrfHeaderName ?? 'X-CSRF-Token'
  const tokenStorageKey = options.tokenStorageKey ?? 'token'
  const refreshEndpoint = options.refreshEndpoint ?? '/auth/refresh'
  const resolveLocale = options.getLocale ?? defaultGetLocale

  const api: AxiosInstance = axios.create({
    baseURL,
    withCredentials: true,
    headers: {
      'Content-Type': 'application/json',
    },
  })

  function getCsrfToken(): string | null {
    if (typeof document === 'undefined') return null
    const regex = new RegExp(`(?:^|;\\s*)${escapeRegExp(csrfCookieName)}=([^;]+)`)
    const match = document.cookie.match(regex)
    return match ? decodeURIComponent(match[1]) : null
  }

  api.interceptors.request.use((config) => {
    if (typeof localStorage !== 'undefined') {
      const token = localStorage.getItem(tokenStorageKey)
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
    }
    config.headers['Accept-Language'] = resolveLocale()
    return config
  })

  let refreshPromise: Promise<string | null> | null = null

  async function refreshAccessToken(): Promise<string | null> {
    try {
      const csrfToken = getCsrfToken()
      const response = await axios.post(
        `${baseURL}${refreshEndpoint}`,
        {},
        {
          withCredentials: true,
          headers: csrfToken ? { [csrfHeaderName]: csrfToken } : undefined,
        }
      )
      const newToken: string = response.data.access_token
      if (typeof localStorage !== 'undefined') {
        localStorage.setItem(tokenStorageKey, newToken)
        localStorage.removeItem('refresh_token')
      }
      return newToken
    } catch {
      return null
    }
  }

  api.interceptors.response.use(
    (response) => response,
    async (error) => {
      const originalRequest = error.config
      const url: string = originalRequest?.url || ''
      const isAuthEndpoint =
        url.includes('/auth/login') ||
        url.includes(refreshEndpoint) ||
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

        if (typeof localStorage !== 'undefined') {
          localStorage.removeItem(tokenStorageKey)
          localStorage.removeItem('refresh_token')
        }
        if (options.onSessionExpired) {
          options.onSessionExpired()
        } else if (
          typeof window !== 'undefined' &&
          window.location.pathname !== '/' &&
          !window.location.pathname.includes('/login')
        ) {
          window.location.href = '/login?expired=true'
        }
      }

      const status: number | undefined = error.response?.status
      if (!url.includes('/logs/frontend') && options.onError) {
        options.onError({
          status,
          method: originalRequest?.method?.toUpperCase() || 'GET',
          url,
          detail: error.response?.data?.detail,
        })
      }

      return Promise.reject(error)
    }
  )

  const authApi = {
    forgotPassword: (email: string) => api.post('/auth/forgot-password', { email }),
    resetPassword: (data: Record<string, unknown>) => api.post('/auth/reset-password', data),
    verifyEmail: (token: string) =>
      api.get(`/auth/verify-email?token=${encodeURIComponent(token)}`),
    resendVerification: (email: string) => api.post('/auth/resend-verification', { email }),
  }

  return {
    api,
    authApi,
    getCsrfToken,
  }
}
