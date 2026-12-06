import { createAutumI18n, type LocaleDictionary } from '@autum/stack-py-vue'

export type { LocaleDictionary, LocaleOption } from '@autum/stack-py-vue'

const appLocaleModules = import.meta.glob<{ default?: LocaleDictionary } & LocaleDictionary>(
  '../locales/*.json',
  { eager: true }
)

const appMessages: Record<string, LocaleDictionary> = {}
for (const [path, mod] of Object.entries(appLocaleModules)) {
  const data = (mod.default ?? mod) as LocaleDictionary
  const fileCode = path.split('/').pop()?.replace('.json', '') || ''
  const code = data._meta?.code || fileCode
  if (code) {
    appMessages[code] = data
  }
}

export const DEFAULT_LOCALE = 'en'

const i18n = createAutumI18n({
  defaultLocale: DEFAULT_LOCALE,
  messages: appMessages,
})

export const availableLocales = i18n.availableLocales
export const getLocale = i18n.getLocale
export const setLocale = i18n.setLocale
export const isSupportedLocale = i18n.isSupportedLocale
export const t = i18n.t
export const useI18n = i18n.useI18n
