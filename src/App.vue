<template>
  <div class="app" :class="{ dark: configStore.theme === 'dark' }">
    <NavBar />
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { watch } from 'vue'
import NavBar from './components/NavBar.vue'
import { useConfigStore } from '@/stores/config'

const configStore = useConfigStore()

watch(
  () => configStore.theme,
  (newTheme) => {
    if (newTheme === 'dark') {
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.classList.remove('dark')
    }
  },
  { immediate: true }
)
</script>

<style scoped>
.app {
  min-height: 100vh;
  background-color: var(--bg-primary);
  background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><text x="10" y="40" font-size="30" opacity="0.03">🐾</text><text x="60" y="80" font-size="20" opacity="0.03">🐾</text></svg>');
  transition: background-color 0.3s ease;
}

.main-content {
  padding: 20px;
  max-width: 1600px;
  margin: 0 auto;
}
</style>
