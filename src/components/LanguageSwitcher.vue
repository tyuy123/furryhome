<template>
  <div class="language-switcher">
    <button 
      class="lang-btn" 
      @click="toggleDropdown"
      :title="currentLocaleLabel"
    >
      <span class="flag">{{ currentFlag }}</span>
      <span class="label">{{ currentShortLabel }}</span>
      <span class="arrow" :class="{ open: isOpen }">▼</span>
    </button>
    
    <div v-if="isOpen" class="dropdown">
      <div 
        v-for="locale in LOCALES" 
        :key="locale.value"
        class="dropdown-item"
        :class="{ active: currentLocale === locale.value }"
        @click="selectLocale(locale.value)"
      >
        <span class="flag">{{ locale.flag }}</span>
        <span class="label">{{ locale.label }}</span>
        <span v-if="currentLocale === locale.value" class="check">✓</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { setLocale, LOCALES, type LocaleType } from '@/locales'

const { locale } = useI18n()
const isOpen = ref(false)

const currentLocale = computed(() => locale.value as LocaleType)

const currentLocaleLabel = computed(() => {
  const found = LOCALES.find(l => l.value === currentLocale.value)
  return found ? found.label : ''
})

const currentFlag = computed(() => {
  const found = LOCALES.find(l => l.value === currentLocale.value)
  return found ? found.flag : ''
})

const currentShortLabel = computed(() => {
  return currentLocale.value === 'zh-CN' ? '中' : 'EN'
})

const toggleDropdown = () => {
  isOpen.value = !isOpen.value
}

const selectLocale = (newLocale: LocaleType) => {
  if (newLocale !== currentLocale.value) {
    setLocale(newLocale)
  }
  isOpen.value = false
}

const closeDropdown = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (!target.closest('.language-switcher')) {
    isOpen.value = false
  }
}

if (typeof window !== 'undefined') {
  document.addEventListener('click', closeDropdown)
}
</script>

<style scoped>
.language-switcher {
  position: relative;
  display: inline-block;
}

.lang-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 8px 12px;
  background: none;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  color: #333;
  font-size: 14px;
  transition: all 0.2s ease;
}

.lang-btn:hover {
  background: rgba(0, 0, 0, 0.05);
}

.lang-btn .flag {
  font-size: 16px;
}

.lang-btn .label {
  font-weight: 500;
}

.lang-btn .arrow {
  font-size: 10px;
  color: #888;
  transition: transform 0.2s ease;
}

.lang-btn .arrow.open {
  transform: rotate(180deg);
}

.dropdown {
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 4px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  min-width: 140px;
  z-index: 1000;
  overflow: hidden;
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
}

.dropdown-item:hover {
  background: #f5f5f5;
}

.dropdown-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.dropdown-item.active:hover {
  background: linear-gradient(135deg, #5a6fd6 0%, #6a4190 100%);
}

.dropdown-item .flag {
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
