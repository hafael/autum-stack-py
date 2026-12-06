import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../services/api'
import { getLocale, isSupportedLocale, setLocale } from '../i18n'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || null)
  
  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin' || user.value?.role === 'superadmin')
  const isSuperAdmin = computed(() => user.value?.role === 'superadmin')

  async function login(credentials: any) {
    const formData = new FormData()
    formData.append('username', credentials.username)
    formData.append('password', credentials.password)
    if (credentials.remember) {
      formData.append('remember', 'true')
    }

    const response = await api.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    const newToken = response.data.access_token
    const newRefreshToken = response.data.refresh_token
    token.value = newToken
    localStorage.setItem('token', newToken)
    if (newRefreshToken) {
      localStorage.setItem('refresh_token', newRefreshToken)
    }
    
    await fetchUser()
  }

  async function register(userData: any) {
    await api.post('/auth/register', {
      username: userData.username,
      email: userData.email,
      password: userData.password,
      invite_code: userData.invite_code,
      language: userData.language || getLocale()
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
    } catch (error) {
      logout()
    }
  }

  async function dismissPWAModal() {
    try {
      const response = await api.post('/auth/dismiss-pwa-modal')
      user.value = response.data
    } catch (e) { console.error(e) }
  }

  function logout() {
    const refreshToken = localStorage.getItem('refresh_token')
    if (refreshToken) {
      api.post('/auth/logout', { refresh_token: refreshToken }).catch(() => {})
    }
    user.value = null
    token.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('refresh_token')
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
    logout
  }
})
