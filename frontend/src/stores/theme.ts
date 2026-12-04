import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

export const useThemeStore = defineStore('theme', () => {
  const theme = ref(localStorage.getItem('theme') || 'system')

  const applyTheme = () => {
    const root = window.document.documentElement
    const isDark = 
      theme.value === 'dark' || 
      (theme.value === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches)
    
    if (isDark) {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }
    
    if (theme.value !== 'system') {
      localStorage.setItem('theme', theme.value)
    } else {
      localStorage.removeItem('theme')
    }
  }

  const toggleTheme = () => {
    if (theme.value === 'light') theme.value = 'dark'
    else if (theme.value === 'dark') theme.value = 'system'
    else theme.value = 'light'
    applyTheme()
  }

  const setTheme = (newTheme: 'light' | 'dark' | 'system') => {
    theme.value = newTheme
    applyTheme()
  }

  // Monitorar mudanças no sistema caso o tema seja 'system'
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
    if (theme.value === 'system') applyTheme()
  })

  return {
    theme,
    toggleTheme,
    setTheme,
    applyTheme
  }
})
