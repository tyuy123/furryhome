<template>
  <div class="app">
    <NavBar />
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import NavBar from './components/NavBar.vue'
</script>

<style scoped>
.app {
  min-height: 100vh;
  background-color: #fff8e6;
  background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><text x="10" y="40" font-size="30" opacity="0.05">🐾</text><text x="60" y="80" font-size="20" opacity="0.05">🐾</text></svg>');
}

.main-content {
  padding: 20px;
  max-width: 1600px;
  margin: 0 auto;
}
</style>
