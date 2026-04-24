import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { Config } from '@/types'

const CONFIG_KEY = 'furryhome_config'

export const useConfigStore = defineStore('config', () => {
  const config = ref<Config>({
    theme: 'light',
    language: 'zh-CN',
    notifications: true
  })

  const theme = computed(() => config.value.theme)
  const language = computed(() => config.value.language)
  const notifications = computed(() => config.value.notifications)

  const loadConfig = () => {
    const saved = localStorage.getItem(CONFIG_KEY)
    if (saved) {
      try {
        const parsed = JSON.parse(saved) as Partial<Config>
        config.value = { ...config.value, ...parsed }
      } catch {
        console.log('Failed to parse config')
      }
    }
  }

  const saveConfig = () => {
    localStorage.setItem(CONFIG_KEY, JSON.stringify(config.value))
  }

  const setTheme = (newTheme: 'light' | 'dark') => {
    config.value.theme = newTheme
    saveConfig()
  }

  const setLanguage = (newLanguage: string) => {
    config.value.language = newLanguage
    saveConfig()
  }

  const setNotifications = (enabled: boolean) => {
    config.value.notifications = enabled
    saveConfig()
  }

  const toggleTheme = () => {
    config.value.theme = config.value.theme === 'light' ? 'dark' : 'light'
    saveConfig()
  }

  loadConfig()

  return {
    config,
    theme,
    language,
    notifications,
    loadConfig,
    saveConfig,
    setTheme,
    setLanguage,
    setNotifications,
    toggleTheme
  }
})
