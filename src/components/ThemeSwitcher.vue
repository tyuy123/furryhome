<template>
  <div class="theme-switcher">
    <button 
      class="theme-btn" 
      @click="toggleDropdown"
      :title="currentThemeLabel"
    >
      <span class="icon">{{ currentIcon }}</span>
      <span class="label">{{ currentShortLabel }}</span>
      <span class="arrow" :class="{ open: isOpen }">▼</span>
    </button>
    
    <div v-if="isOpen" class="dropdown">
      <div 
        v-for="theme in THEMES" 
        :key="theme.value"
        class="dropdown-item"
        :class="{ active: configStore.theme === theme.value }"
        @click="selectTheme(theme.value)"
      >
        <span class="icon">{{ theme.icon }}</span>
        <span class="label">{{ theme.label }}</span>
        <span v-if="configStore.theme === theme.value" class="check">✓</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useConfigStore } from '@/stores/config'

const THEMES = [
  { value: 'light' as const, label: '浅色模式', icon: '☀️', shortLabel: '明' },
  { value: 'dark' as const, label: '深色模式', icon: '🌙', shortLabel: '暗' }
]

type ThemeType = 'light' | 'dark'

const configStore = useConfigStore()
const isOpen = ref(false)

const currentThemeLabel = computed(() => {
  const found = THEMES.find(t => t.value === configStore.theme)
  return found ? found.label : ''
})

const currentIcon = computed(() => {
  const found = THEMES.find(t => t.value === configStore.theme)
  return found ? found.icon : '☀️'
})

const currentShortLabel = computed(() => {
  const found = THEMES.find(t => t.value === configStore.theme)
  return found ? found.shortLabel : '明'
})

const toggleDropdown = () => {
  isOpen.value = !isOpen.value
}

const selectTheme = (newTheme: ThemeType) => {
  if (newTheme !== configStore.theme) {
    configStore.setTheme(newTheme)
  }
  isOpen.value = false
}

const closeDropdown = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (!target.closest('.theme-switcher')) {
    isOpen.value = false
  }
}

if (typeof window !== 'undefined') {
  document.addEventListener('click', closeDropdown)
}
</script>

<style scoped>
.theme-switcher {
  position: relative;
  display: inline-block;
}

.theme-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 8px 12px;
  background: none;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  color: var(--text-primary);
  font-size: 14px;
  transition: all 0.2s ease;
}

.theme-btn:hover {
  background: var(--bg-hover);
}

.theme-btn .icon {
  font-size: 16px;
}

.theme-btn .label {
  font-weight: 500;
}

.theme-btn .arrow {
  font-size: 10px;
  color: var(--text-tertiary);
  transition: transform 0.2s ease;
}

.theme-btn .arrow.open {
  transform: rotate(180deg);
}

.dropdown {
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 4px;
  background: var(--bg-card);
  border-radius: 12px;
  box-shadow: 0 4px 20px var(--shadow-color);
  min-width: 140px;
  z-index: 1000;
  overflow: hidden;
  border: 1px solid var(--border-color);
  animation: dropdownFadeIn 0.2s ease;
}

@keyframes dropdownFadeIn {
  from {
    opacity: 0;
    transform: translateY(-8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  cursor: pointer;
  transition: background 0.2s ease;
  color: var(--text-primary);
}

.dropdown-item:hover {
  background: var(--bg-hover);
}

.dropdown-item.active {
  background: linear-gradient(135deg, var(--accent-orange) 0%, #ff8787 100%);
  color: white;
}

.dropdown-item.active:hover {
  background: linear-gradient(135deg, #e55b5b 0%, #ff6b6b 100%);
}

.dropdown-item .icon {
  font-size: 18px;
}

.dropdown-item .label {
  flex: 1;
  font-size: 14px;
}

.dropdown-item .check {
  font-size: 12px;
  opacity: 0.8;
}
</style>
