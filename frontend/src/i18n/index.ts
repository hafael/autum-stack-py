import { computed, ref } from 'vue'

export interface LocaleOption {
  code: string
  name: string
}

export const DEFAULT_LOCALE = 'en'
const STORAGE_KEY = 'locale'

type LocaleDictionary = Record<string, any>

const localeModules = import.meta.glob<{ default?: LocaleDictionary } & LocaleDictionary>(
  '../locales/*.json',
  { eager: true }
)

const messages: Record<string, LocaleDictionary> = {}
const localeMetaList: LocaleOption[] = []

for (const [path, mod] of Object.entries(localeModules)) {
  const data = (mod.default ?? mod) as LocaleDictionary
  const fileCode = path.split('/').pop()?.replace('.json', '') || ''
  const code = data._meta?.code || fileCode
  const name = data._meta?.name || code
  if (code) {
    messages[code] = data
    localeMetaList.push({ code, name })
  }
}

localeMetaList.sort((a, b) => {
  if (a.code === DEFAULT_LOCALE) return -1
  if (b.code === DEFAULT_LOCALE) return 1
  return a.code.localeCompare(b.code)
})

export const availableLocales: LocaleOption[] = localeMetaList

export function isSupportedLocale(code?: string | null): code is string {
  return Boolean(code && Object.prototype.hasOwnProperty.call(messages, code))
}

function getInitialLocale(): string {
  if (typeof window !== 'undefined' && window.localStorage) {
    const saved = window.localStorage.getItem(STORAGE_KEY)
    if (isSupportedLocale(saved)) {
      return saved
    }
  }
  return DEFAULT_LOCALE
}

const currentLocale = ref<string>(getInitialLocale())

if (typeof document !== 'undefined') {
  document.documentElement.lang = currentLocale.value
}

export function getLocale(): string {
  return currentLocale.value
}

export function setLocale(code: string): void {
  if (!isSupportedLocale(code)) {
    return
  }
  currentLocale.value = code
  if (typeof window !== 'undefined' && window.localStorage) {
    window.localStorage.setItem(STORAGE_KEY, code)
  }
  if (typeof document !== 'undefined') {
    document.documentElement.lang = code
  }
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

export function t(key: string, params?: Record<string, string | number>): string {
  let template = resolveKey(messages[currentLocale.value], key)
  if (template === undefined && currentLocale.value !== DEFAULT_LOCALE) {
    template = resolveKey(messages[DEFAULT_LOCALE], key)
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

export function useI18n() {
  return {
    t,
    locale: computed({
      get: () => currentLocale.value,
      set: (val: string) => setLocale(val)
    }),
    setLocale,
    availableLocales
  }
}
