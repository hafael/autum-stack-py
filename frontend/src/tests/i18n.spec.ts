import { describe, it, expect, beforeEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import { useI18n, setLocale, DEFAULT_LOCALE } from '../i18n'
import HeaderComponent from '../components/HeaderComponent.vue'
import ProfileSettingsForm from '../components/profile/ProfileSettingsForm.vue'
import { useAuthStore } from '../stores/auth'

Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation((query) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn()
  }))
})

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: { template: '<div>Home</div>' } },
    { path: '/login', component: { template: '<div>Login</div>' } },
    { path: '/register', component: { template: '<div>Register</div>' } },
    { path: '/dashboard', component: { template: '<div>Dashboard</div>' } },
    { path: '/profile', component: { template: '<div>Profile</div>' } },
    { path: '/admin', component: { template: '<div>Admin</div>' } }
  ]
})

describe('i18n', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    setLocale(DEFAULT_LOCALE)
  })

  it('defaults to English and translates between en, pt-BR, and es', () => {
    const { locale, t, availableLocales } = useI18n()

    expect(locale.value).toBe('en')
    expect(availableLocales.map((l) => l.code)).toEqual(['en', 'es', 'pt-BR'])
    expect(t('nav.login')).toBe('Sign In')

    setLocale('pt-BR')
    expect(locale.value).toBe('pt-BR')
    expect(t('nav.login')).toBe('Entrar')

    setLocale('es')
    expect(locale.value).toBe('es')
    expect(t('nav.login')).toBe('Iniciar Sesión')
  })

  it('renders language selector in HeaderComponent only when unauthenticated', async () => {
    await router.push('/')
    await router.isReady()

    const auth = useAuthStore()
    auth.token = null

    const guestWrapper = mount(HeaderComponent, {
      global: { plugins: [router] }
    })
    expect(guestWrapper.find('button[aria-label="Select language"]').exists()).toBe(true)

    auth.token = 'fake-jwt-token'
    auth.user = { id: 1, username: 'alice', email: 'alice@example.com', role: 'user' } as any
    await guestWrapper.vm.$nextTick()

    expect(guestWrapper.find('button[aria-label="Select language"]').exists()).toBe(false)
  })

  it('renders language selector in ProfileSettingsForm when authenticated', () => {
    const profile = {
      full_name: 'Alice',
      username: 'alice',
      email: 'alice@example.com',
      language: 'en',
      state: '',
      city: ''
    }
    const passwordForm = { password: '', confirmPassword: '' }

    const wrapper = mount(ProfileSettingsForm, {
      props: {
        profile,
        passwordForm,
        isSaving: false
      }
    })

    const options = wrapper.findAll('option').map((o) => o.text())
    expect(options).toContain('English')
    expect(options).toContain('Português (BR)')
    expect(options).toContain('Español')
  })
})
