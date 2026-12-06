import { defineStore } from 'pinia'
import { ref } from 'vue'

export type ThemeMode = 'light' | 'dark' | 'system'

export const useThemeStore = defineStore('theme', () => {
  const theme = ref<ThemeMode>(
    (typeof localStorage !== 'undefined'
      ? (localStorage.getItem('theme') as ThemeMode | null)
      : null) || 'system'
  )

  const prefersDark = () =>
    typeof window !== 'undefined' &&
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-color-scheme: dark)').matches

  const applyTheme = () => {
    if (typeof window === 'undefined' || !window.document) return
    const root = window.document.documentElement
    const isDark = theme.value === 'dark' || (theme.value === 'system' && prefersDark())

    if (isDark) {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }

    if (typeof localStorage !== 'undefined') {
      if (theme.value !== 'system') {
        localStorage.setItem('theme', theme.value)
      } else {
        localStorage.removeItem('theme')
      }
    }
  }

  const toggleTheme = () => {
    if (theme.value === 'light') theme.value = 'dark'
    else if (theme.value === 'dark') theme.value = 'system'
    else theme.value = 'light'
    applyTheme()
  }

  const setTheme = (newTheme: ThemeMode) => {
    theme.value = newTheme
    applyTheme()
  }

  if (typeof window !== 'undefined' && typeof window.matchMedia === 'function') {
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
      if (theme.value === 'system') applyTheme()
    })
  }

  return {
    theme,
    toggleTheme,
    setTheme,
    applyTheme,
  }
})
