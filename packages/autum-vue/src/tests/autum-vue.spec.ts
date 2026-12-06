import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import {
  BaseButton,
  BaseInput,
  createApiClient,
  createAuthStore,
  createAutumI18n,
  toastService,
  useThemeStore,
} from '../index'

describe('@autum/stack-py-vue', () => {
  it('renders BaseButton and BaseInput', async () => {
    const btn = mount(BaseButton, {
      props: { variant: 'primary' },
      slots: { default: 'Save' },
    })
    expect(btn.text()).toContain('Save')

    const input = mount(BaseInput, {
      props: { modelValue: 'hello', label: 'Title' },
    })
    expect(input.find('label').text()).toBe('Title')
    await input.find('input').setValue('world')
    expect(input.emitted('update:modelValue')?.[0]).toEqual(['world'])
  })

  it('merges app locales with framework locales in createAutumI18n', () => {
    const i18n = createAutumI18n({
      messages: {
        en: {
          app: { customTitle: 'Acme Workspace' },
        },
      },
    })

    expect(i18n.t('app.customTitle')).toBe('Acme Workspace')
    expect(i18n.t('common.delete')).not.toBe('common.delete')
    expect(i18n.availableLocales.some((l) => l.code === 'pt-BR')).toBe(true)
  })

  it('creates parameterized API client and Auth/Theme stores', () => {
    setActivePinia(createPinia())
    const { api, authApi, getCsrfToken } = createApiClient({
      baseURL: 'https://api.example.com',
      csrfCookieName: 'custom_csrf',
    })

    expect(api.defaults.baseURL).toBe('https://api.example.com')
    expect(typeof authApi.forgotPassword).toBe('function')
    expect(getCsrfToken()).toBeNull()

    const useAuth = createAuthStore({ api, getCsrfToken })
    const auth = useAuth()
    expect(auth.isAuthenticated).toBe(false)

    const theme = useThemeStore()
    theme.setTheme('dark')
    expect(document.documentElement.classList.contains('dark')).toBe(true)

    let received: string | null = null
    toastService.register((msg) => {
      received = msg
    })
    toastService.success('Done')
    expect(received).toBe('Done')
  })
})
