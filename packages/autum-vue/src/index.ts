// UI Components
export { default as BaseButton } from './components/ui/BaseButton.vue'
export { default as BaseDropdown } from './components/ui/BaseDropdown.vue'
export { default as BaseInput } from './components/ui/BaseInput.vue'
export { default as BaseSelect } from './components/ui/BaseSelect.vue'
export { default as DeleteConfirmModal } from './components/ui/DeleteConfirmModal.vue'
export { default as ToastContainer } from './components/ui/ToastContainer.vue'

// API Client
export { createApiClient, type ApiClientOptions } from './api/client'

// Stores
export {
  createAuthStore,
  type AutumUser,
  type CreateAuthStoreOptions,
} from './stores/auth'
export { useThemeStore, type ThemeMode } from './stores/theme'

// Services
export { createLogger, type CreateLoggerOptions, type LogLevel, type LogPayload } from './services/logger'
export { toastService, type ToastType } from './services/toastService'

// i18n
export {
  DEFAULT_LOCALE,
  availableLocales,
  createAutumI18n,
  deepMergeLocales,
  getLocale,
  isSupportedLocale,
  setLocale,
  t,
  useI18n,
  type CreateAutumI18nOptions,
  type LocaleDictionary,
  type LocaleOption,
} from './i18n'
