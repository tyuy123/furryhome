<template>
  <nav class="navbar">
    <div class="nav-container">
      <div class="logo-section" @click="goHome">
        <div class="logo-icon">
          <img src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20cartoon%20icon%20circle%20logo&image_size=square" alt="Logo" class="logo-img" />
        </div>
        <h1 class="logo-text">{{ t('common.home') === 'Home' ? 'Furry Home' : '毛茸茸的家' }}</h1>
      </div>
      
      <div class="search-section">
        <div class="search-box">
          <span class="search-icon" @click="handleSearch">🔍</span>
          <input 
            type="text" 
            :placeholder="searchLoading ? t('common.loading') : t('nav.searchPlaceholder')" 
            class="search-input" 
            v-model="searchText" 
            @keyup.enter="handleSearch"
            :disabled="searchLoading"
          />
        </div>
      </div>
      
      <div class="nav-menu">
        <div 
          class="nav-item" 
          :class="{ active: isActive('/') }"
          @click="goHome"
        >
          <div class="nav-icon home-icon">🏠</div>
          <span class="nav-text">{{ t('nav.home') }}</span>
        </div>
        <div 
          class="nav-item"
          :class="{ active: isActive('/videos') }"
          @click="goVideos"
        >
          <div class="nav-icon video-icon">🎬</div>
          <span class="nav-text">{{ t('video.title') }}</span>
        </div>
        <div 
          class="nav-item"
          @click="goProducts"
        >
          <div class="nav-icon shop-icon">🛍️</div>
          <span class="nav-text">{{ t('nav.shop') }}</span>
        </div>
        
        <div class="nav-item cart-item" @click="goCart">
          <div class="nav-icon cart-icon">
            🛒
            <span v-if="cartStore.cartCount > 0" class="cart-badge">
              {{ cartStore.cartCount > 99 ? '99+' : cartStore.cartCount }}
            </span>
          </div>
          <span class="nav-text">{{ t('nav.cart') }}</span>
        </div>
        
        <div class="nav-item language-item">
          <LanguageSwitcher />
        </div>
        
        <template v-if="!userStore.isLoggedIn">
          <div class="nav-item" @click="goLogin">
            <div class="nav-icon user-icon">👤</div>
            <span class="nav-text">{{ t('nav.login') }}</span>
          </div>
        </template>
        
        <div v-else class="nav-item-dropdown">
          <div class="nav-item dropdown-toggle" @click="toggleDropdown">
            <div class="nav-icon user-icon">👤</div>
            <div class="user-info">
              <span class="nav-text">{{ userStore.nickname || userStore.username }}</span>
              <span class="dropdown-arrow">{{ isDropdownOpen ? '▲' : '▼' }}</span>
            </div>
          </div>
          <div v-if="isDropdownOpen" class="dropdown-menu">
            <div class="dropdown-item" @click="goVirtualPet">
              <span class="dropdown-icon">🐱</span>
              <span>我的宠物</span>
            </div>
            <div class="dropdown-item" @click="goProfile">
              <span class="dropdown-icon">👤</span>
              <span>个人中心</span>
            </div>
            <div class="dropdown-item" @click="goMyVideos">
              <span class="dropdown-icon">🎬</span>
              <span>{{ t('video.myVideos') }}</span>
            </div>
            <div class="dropdown-item" @click="goVideoUpload">
              <span class="dropdown-icon">📤</span>
              <span>{{ t('video.uploadNew') }}</span>
            </div>
            <div class="dropdown-item" @click="goOrders">
              <span class="dropdown-icon">📦</span>
              <span>{{ t('nav.orders') }}</span>
            </div>
            <div class="dropdown-divider"></div>
            <div class="dropdown-item logout-item" @click="handleLogout">
              <span class="dropdown-icon">🚪</span>
              <span>{{ t('nav.logout') }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <SearchModal 
      v-model:visible="showSearchModal" 
      :keyword="searchText"
    />
  </nav>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'
import LanguageSwitcher from './LanguageSwitcher.vue'
import SearchModal from './SearchModal.vue'
import { search } from '@/api/search'
import type { SearchResult } from '@/types'

const router = useRouter()
const route = useRoute()
const { t } = useI18n()
const userStore = useUserStore()
const cartStore = useCartStore()

const searchText = ref('')
const isDropdownOpen = ref(false)
const showSearchModal = ref(false)
const searchLoading = ref(false)

const isActive = (path: string) => {
  return route.path === path
}

const goHome = () => {
  router.push('/')
}

const goProducts = () => {
  router.push('/products')
}

const goVideos = () => {
  router.push('/videos')
}

const goCart = () => {
  router.push('/cart')
}

const goLogin = () => {
  router.push('/login')
}

const goOrders = () => {
  isDropdownOpen.value = false
  router.push('/orders')
}

const goVirtualPet = () => {
  isDropdownOpen.value = false
  router.push('/virtual-pet')
}

const goProfile = () => {
  isDropdownOpen.value = false
  router.push('/profile')
}

const goMyVideos = () => {
  isDropdownOpen.value = false
  router.push('/videos/my')
}

const goVideoUpload = () => {
  isDropdownOpen.value = false
  router.push('/video-upload')
}

const toggleDropdown = () => {
  isDropdownOpen.value = !isDropdownOpen.value
}

const handleLogout = () => {
  isDropdownOpen.value = false
  userStore.logoutAction()
  router.push('/')
}

const handleSearch = async () => {
  const query = searchText.value.trim()
  if (!query) return
  
  searchLoading.value = true
  try {
    const result: SearchResult = await search(query, 20)
    const pets = result.pets || []
    const products = result.products || []
    
    if (pets.length > 0) {
      router.push(`/pets/${pets[0].id}`)
    } else if (products.length > 0) {
      showSearchModal.value = true
    } else {
      showSearchModal.value = true
    }
  } catch (error) {
    console.error('Search failed:', error)
    showSearchModal.value = true
  } finally {
    searchLoading.value = false
  }
}
</script>

<style scoped>
.navbar {
  background-color: #fff8e6;
  padding: 20px 40px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.nav-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1400px;
  margin: 0 auto;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 15px;
  cursor: pointer;
}

.logo-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background-color: #ffe4b5;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border: 3px solid #d2691e;
}

.logo-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.logo-text {
  font-size: 2.5rem;
  color: #5c3a21;
  font-weight: bold;
}

.nav-menu {
  display: flex;
  gap: 20px;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 10px 20px;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.nav-item:hover {
  background-color: #ffe4b5;
  transform: translateY(-2px);
}

.nav-item.active {
  background-color: #ffe4b5;
}

.nav-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  position: relative;
}

.home-icon {
  background-color: #add8e6;
}

.paws-icon {
  background-color: #f5deb3;
}

.shop-icon {
  background-color: #ffdab9;
}

.video-icon {
  background-color: #e6e6fa;
}

.cart-icon {
  background-color: #add8e6;
}

.cart-badge {
  position: absolute;
  top: -5px;
  right: -5px;
  background-color: #ff6b6b;
  color: white;
  font-size: 0.75rem;
  font-weight: bold;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid #fff8e6;
}

.user-icon {
  background-color: #f5deb3;
}

.nav-text {
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
}

.nav-item-dropdown {
  position: relative;
}

.dropdown-toggle {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 10px;
}

.user-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.dropdown-arrow {
  font-size: 0.8rem;
  color: #8b7355;
}

.dropdown-menu {
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 10px;
  background-color: #fffaf0;
  border-radius: 15px;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
  min-width: 160px;
  z-index: 100;
  overflow: hidden;
  border: 2px solid #ffe4b5;
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 18px;
  color: #5c3a21;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.dropdown-item:hover {
  background-color: #ffe4b5;
}

.dropdown-icon {
  font-size: 1.2rem;
}

.dropdown-divider {
  height: 1px;
  background-color: #f5deb3;
  margin: 5px 0;
}

.logout-item {
  color: #ff6b6b;
}

.logout-item:hover {
  background-color: #ff6b6b;
  color: #fff;
}

.search-section {
  display: flex;
  align-items: center;
}

.search-box {
  display: flex;
  align-items: center;
  background-color: #f5deb3;
  padding: 12px 20px;
  border-radius: 25px;
  gap: 10px;
  transition: all 0.3s ease;
}

.search-box:focus-within {
  background-color: #ffe4b5;
  box-shadow: 0 0 0 3px rgba(255, 218, 185, 0.5);
}

.search-icon {
  font-size: 1.5rem;
  color: #8b7355;
  cursor: pointer;
  transition: all 0.3s ease;
}

.search-icon:hover {
  color: #5c3a21;
  transform: scale(1.1);
}

.search-input {
  border: none;
  background: transparent;
  font-size: 1.1rem;
  color: #5c3a21;
  width: 200px;
  outline: none;
}

.search-input::placeholder {
  color: #a0826d;
}

@media (max-width: 1200px) {
  .nav-container {
    flex-wrap: wrap;
    gap: 20px;
  }
  
  .nav-menu {
    order: 3;
    width: 100%;
    justify-content: center;
  }
  
  .logo-section,
  .search-section {
    order: 1;
  }
  
  .search-input {
    width: 150px;
  }
}

@media (max-width: 768px) {
  .navbar {
    padding: 15px 20px;
  }
  
  .logo-icon {
    width: 60px;
    height: 60px;
  }
  
  .logo-text {
    font-size: 1.8rem;
  }
  
  .nav-menu {
    gap: 10px;
    flex-wrap: wrap;
  }
  
  .nav-item {
    padding: 8px 12px;
  }
  
  .nav-icon {
    width: 45px;
    height: 45px;
    font-size: 1.5rem;
  }
  
  .nav-text {
    font-size: 0.9rem;
  }
  
  .search-input {
    width: 120px;
  }
  
  .search-box {
    padding: 10px 15px;
  }
  
  .dropdown-menu {
    position: fixed;
    top: auto;
    right: 50%;
    transform: translateX(0);
  }
}
</style>
