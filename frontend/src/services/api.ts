import { createApiClient } from '@autum/stack-py-vue'
import { getLocale } from '../i18n'
import { logger } from './logger'

const baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const client = createApiClient({
  baseURL,
  getLocale,
  onSessionExpired: () => {
    if (window.location.pathname !== '/' && !window.location.pathname.includes('/login')) {
      window.location.href = '/login?expired=true'
    }
  },
  onError: ({ status, method, url, detail }) => {
    if (!status || status >= 500) {
      logger.error(`API request failed: ${method} ${url}`, {
        status: status ?? 'NETWORK_ERROR',
        detail,
      })
    } else if (status >= 400 && status !== 401) {
      logger.warning(`API client error (${status}): ${method} ${url}`, { status })
    }
  },
})

export const getCsrfToken = client.getCsrfToken
export const authApi = client.authApi
export default client.api
