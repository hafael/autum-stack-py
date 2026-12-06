import { createAuthStore } from '@autum/stack-py-vue'
import api, { getCsrfToken } from '../services/api'
import { getLocale, isSupportedLocale, setLocale } from '../i18n'

export const useAuthStore = createAuthStore({
  api,
  getCsrfToken,
  getLocale,
  isSupportedLocale,
  setLocale,
})
