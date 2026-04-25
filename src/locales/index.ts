import { createI18n } from 'vue-i18n'
import { zhCN } from './zh-CN'
import { enUS } from './en-US'

type LocaleType = 'zh-CN' | 'en-US'

const LOCALE_KEY = 'furryhome_locale'

const messages = {
  'zh-CN': zhCN,
  'en-US': enUS
}

const getSavedLocale = (): LocaleType => {
  const saved = localStorage.getItem(LOCALE_KEY)
  if (saved && (saved === 'zh-CN' || saved === 'en-US')) {
    return saved as LocaleType
  }
  const browserLang = navigator.language
  if (browserLang.startsWith('zh')) {
    return 'zh-CN'
  }
  return 'en-US'
}

const i18n = createI18n({
  legacy: false,
  locale: getSavedLocale(),
  fallbackLocale: 'zh-CN',
  messages,
  globalInjection: true
})

export const setLocale = (locale: LocaleType) => {
  i18n.global.locale.value = locale
  localStorage.setItem(LOCALE_KEY, locale)
  document.documentElement.lang = locale === 'zh-CN' ? 'zh' : 'en'
}

export const getLocale = (): LocaleType => {
  return i18n.global.locale.value as LocaleType
}

export const LOCALES: { value: LocaleType; label: string; flag: string }[] = [
  { value: 'zh-CN', label: '中文', flag: '🇨🇳' },
  { value: 'en-US', label: 'English', flag: '🇺🇸' }
]

export default i18n
