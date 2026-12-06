import { computed, ref } from 'vue'
import enLocale from './locales/en.json'
import esLocale from './locales/es.json'
import ptBRLocale from './locales/pt-BR.json'

export interface LocaleOption {
  code: string
  name: string
}

export type LocaleDictionary = Record<string, any>

export interface CreateAutumI18nOptions {
  defaultLocale?: string
  storageKey?: string
  messages?: Record<string, LocaleDictionary>
}

const DEFAULT_FRAMEWORK_MESSAGES: Record<string, LocaleDictionary> = {
  en: enLocale,
  es: esLocale,
  'pt-BR': ptBRLocale,
}

export function deepMergeLocales(
  base: LocaleDictionary,
  override: LocaleDictionary
): LocaleDictionary {
  const result: LocaleDictionary = { ...base }
  for (const [key, value] of Object.entries(override)) {
    if (
      value &&
      typeof value === 'object' &&
      !Array.isArray(value) &&
      result[key] &&
      typeof result[key] === 'object' &&
      !Array.isArray(result[key])
    ) {
      result[key] = deepMergeLocales(result[key], value)
    } else {
      result[key] = value
    }
  }
  return result
}

function resolveKey(dict: LocaleDictionary | undefined, key: string): string | undefined {
  if (!dict) return undefined
  let current: any = dict
  for (const part of key.split('.')) {
    if (current == null || typeof current !== 'object' || !(part in current)) {
      return undefined
    }
    current = current[part]
  }
  return typeof current === 'string' ? current : undefined
}

export function createAutumI18n(options: CreateAutumI18nOptions = {}) {
  const defaultLocale = options.defaultLocale ?? 'en'
  const storageKey = options.storageKey ?? 'locale'

  const messages: Record<string, LocaleDictionary> = {}
  for (const [code, dict] of Object.entries(DEFAULT_FRAMEWORK_MESSAGES)) {
    messages[code] = dict
  }
  if (options.messages) {
    for (const [code, dict] of Object.entries(options.messages)) {
      messages[code] = messages[code] ? deepMergeLocales(messages[code], dict) : dict
    }
  }

  const availableLocales: LocaleOption[] = Object.entries(messages)
    .map(([code, data]) => ({
      code: data._meta?.code || code,
      name: data._meta?.name || code,
    }))
    .sort((a, b) => {
      if (a.code === defaultLocale) return -1
      if (b.code === defaultLocale) return 1
      return a.code.localeCompare(b.code)
    })

  function isSupportedLocale(code?: string | null): code is string {
    return Boolean(code && Object.prototype.hasOwnProperty.call(messages, code))
  }

  function getInitialLocale(): string {
    if (typeof window !== 'undefined' && window.localStorage) {
      const saved = window.localStorage.getItem(storageKey)
      if (isSupportedLocale(saved)) {
        return saved
      }
    }
    return defaultLocale
  }

  const currentLocale = ref<string>(getInitialLocale())

  if (typeof document !== 'undefined') {
    document.documentElement.lang = currentLocale.value
  }

  function getLocale(): string {
    return currentLocale.value
  }

  function setLocale(code: string): void {
    if (!isSupportedLocale(code)) {
      return
    }
    currentLocale.value = code
    if (typeof window !== 'undefined' && window.localStorage) {
      window.localStorage.setItem(storageKey, code)
    }
    if (typeof document !== 'undefined') {
      document.documentElement.lang = code
    }
  }

  function t(key: string, params?: Record<string, string | number>): string {
    let template = resolveKey(messages[currentLocale.value], key)
    if (template === undefined && currentLocale.value !== defaultLocale) {
      template = resolveKey(messages[defaultLocale], key)
    }
    if (template === undefined) {
      return key
    }
    if (!params) {
      return template
    }
    return template.replace(/\{(\w+)\}/g, (_, paramKey) =>
      Object.prototype.hasOwnProperty.call(params, paramKey)
        ? String(params[paramKey])
        : `{${paramKey}}`
    )
  }

  function useI18n() {
    return {
      t,
      locale: computed({
        get: () => currentLocale.value,
        set: (val: string) => setLocale(val),
      }),
      setLocale,
      availableLocales,
    }
  }

  return {
    DEFAULT_LOCALE: defaultLocale,
    availableLocales,
    isSupportedLocale,
    getLocale,
    setLocale,
    t,
    useI18n,
  }
}

const defaultI18n = createAutumI18n()

export const DEFAULT_LOCALE = defaultI18n.DEFAULT_LOCALE
export const availableLocales = defaultI18n.availableLocales
export const isSupportedLocale = defaultI18n.isSupportedLocale
export const getLocale = defaultI18n.getLocale
export const setLocale = defaultI18n.setLocale
export const t = defaultI18n.t
export const useI18n = defaultI18n.useI18n
