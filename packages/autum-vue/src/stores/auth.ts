import type { AxiosInstance } from 'axios'
import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import {
  getLocale as defaultGetLocale,
  isSupportedLocale as defaultIsSupportedLocale,
  setLocale as defaultSetLocale,
} from '../i18n'

export interface AutumUser {
  id: number
  username: string
  email: string
  role: string
  language?: string
  full_name?: string | null
  avatar_url?: string | null
  is_verified?: boolean
  is_active?: boolean
}

export interface CreateAuthStoreOptions {
  api: AxiosInstance
  getCsrfToken?: () => string | null
  csrfHeaderName?: string
  tokenStorageKey?: string
  storeId?: string
  getLocale?: () => string
  setLocale?: (code: string) => void
  isSupportedLocale?: (code?: string | null) => boolean
}

export function createAuthStore(options: CreateAuthStoreOptions) {
  const {
    api,
    getCsrfToken = () => null,
    csrfHeaderName = 'X-CSRF-Token',
    tokenStorageKey = 'token',
    storeId = 'auth',
    getLocale = defaultGetLocale,
    setLocale = defaultSetLocale,
    isSupportedLocale = defaultIsSupportedLocale,
  } = options

  return defineStore(storeId, () => {
    const user = ref<AutumUser | null>(null)
    const token = ref<string | null>(
      typeof localStorage !== 'undefined' ? localStorage.getItem(tokenStorageKey) : null
    )

    const isAuthenticated = computed(() => !!token.value)
    const isAdmin = computed(
      () => user.value?.role === 'admin' || user.value?.role === 'superadmin'
    )
    const isSuperAdmin = computed(() => user.value?.role === 'superadmin')

    async function login(credentials: {
      username: string
      password: string
      remember?: boolean
    }) {
      const formData = new FormData()
      formData.append('username', credentials.username)
      formData.append('password', credentials.password)
      if (credentials.remember) {
        formData.append('remember', 'true')
      }

      const response = await api.post('/auth/login', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      const newToken: string = response.data.access_token
      token.value = newToken
      if (typeof localStorage !== 'undefined') {
        localStorage.setItem(tokenStorageKey, newToken)
        localStorage.removeItem('refresh_token')
      }

      await fetchUser()
    }

    async function register(userData: {
      username: string
      email: string
      password: string
      invite_code?: string
      language?: string
    }) {
      await api.post('/auth/register', {
        username: userData.username,
        email: userData.email,
        password: userData.password,
        invite_code: userData.invite_code,
        language: userData.language || getLocale(),
      })
    }

    async function fetchUser() {
      if (!token.value) return
      try {
        const response = await api.get('/auth/me')
        user.value = response.data
        if (isSupportedLocale(response.data?.language)) {
          setLocale(response.data.language)
        }
      } catch {
        logout()
      }
    }

    function logout() {
      const csrfToken = getCsrfToken()
      api
        .post(
          '/auth/logout',
          {},
          { headers: csrfToken ? { [csrfHeaderName]: csrfToken } : undefined }
        )
        .catch(() => {})
      user.value = null
      token.value = null
      if (typeof localStorage !== 'undefined') {
        localStorage.removeItem(tokenStorageKey)
        localStorage.removeItem('refresh_token')
      }
    }

    return {
      user,
      token,
      isAuthenticated,
      isAdmin,
      isSuperAdmin,
      login,
      register,
      fetchUser,
      logout,
    }
  })
}
