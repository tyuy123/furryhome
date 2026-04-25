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
        
        <div class="nav-item messages-item" v-if="userStore.isLoggedIn" @click="goMessages">
          <div class="nav-icon messages-icon">
            💬
            <span v-if="unreadMessageCount > 0" class="messages-badge">
              {{ unreadMessageCount > 99 ? '99+' : unreadMessageCount }}
            </span>
          </div>
          <span class="nav-text">私信</span>
        </div>
        
        <div class="nav-item support-item" v-if="userStore.isLoggedIn" @click="goSupport">
          <div class="nav-icon support-icon">
            🎧
          </div>
          <span class="nav-text">客服</span>
        </div>
        
        <div class="nav-item language-item">
          <LanguageSwitcher />
        </div>
        
        <div class="nav-item theme-item">
          <ThemeSwitcher />
        </div>
        
        <template v-if="!userStore.isLoggedIn">
          <div class="nav-item" @click="goLogin">
            <div class="nav-icon user-icon">👤</div>
            <span class="nav-text">{{ t('nav.login') }}</span>
          </div>
        </template>
        
        <div 
          v-else 
          class="nav-item-dropdown"
          @mouseenter="handleDropdownHover(true)"
          @mouseleave="handleDropdownHover(false)"
        >
          <div class="nav-item dropdown-toggle">
            <div class="nav-icon user-icon">👤</div>
            <div class="user-info">
              <span class="nav-text">{{ userStore.nickname || userStore.username }}</span>
              <span class="dropdown-arrow">{{ isDropdownOpen ? '▲' : '▼' }}</span>
            </div>
          </div>
          <transition name="dropdown">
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
              <div class="dropdown-item" @click="goMessages">
                <span class="dropdown-icon">💬</span>
                <span>私信</span>
              </div>
              <div class="dropdown-item" @click="goSupport">
                <span class="dropdown-icon">🎧</span>
                <span>客服</span>
              </div>
              <div class="dropdown-item" @click="goOrders">
                <span class="dropdown-icon">📦</span>
                <span>{{ t('nav.orders') }}</span>
              </div>
              <div class="dropdown-item" @click="goPointsMall">
                <span class="dropdown-icon">⭐</span>
                <span>积分商城</span>
              </div>
              <div class="dropdown-divider"></div>
              <div class="dropdown-item logout-item" @click="handleLogout">
                <span class="dropdown-icon">🚪</span>
                <span>{{ t('nav.logout') }}</span>
              </div>
            </div>
          </transition>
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
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'
import LanguageSwitcher from './LanguageSwitcher.vue'
import ThemeSwitcher from './ThemeSwitcher.vue'
import SearchModal from './SearchModal.vue'
import { search } from '@/api/search'
import { getUnreadCount } from '@/api/message'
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
const unreadMessageCount = ref(0)
let dropdownTimer: number | null = null
let unreadCheckInterval: number | null = null

const fetchUnreadCount = async () => {
  if (!userStore.isLoggedIn) {
    unreadMessageCount.value = 0
    return
  }
  
  try {
    const res = await getUnreadCount()
    unreadMessageCount.value = res.unread_count || 0
  } catch (e) {
    console.error('Failed to fetch unread count:', e)
  }
}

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

const goMessages = () => {
  isDropdownOpen.value = false
  router.push('/messages')
}

const goSupport = () => {
  isDropdownOpen.value = false
  router.push('/support')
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

const goPointsMall = () => {
  isDropdownOpen.value = false
  router.push('/points-mall')
}

const handleDropdownHover = (isEnter: boolean) => {
  if (dropdownTimer) {
    clearTimeout(dropdownTimer)
    dropdownTimer = null
  }
  
  if (isEnter) {
    isDropdownOpen.value = true
  } else {
    dropdownTimer = window.setTimeout(() => {
      isDropdownOpen.value = false
    }, 200)
  }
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

onMounted(() => {
  if (userStore.isLoggedIn) {
    fetchUnreadCount()
  }
  unreadCheckInterval = window.setInterval(fetchUnreadCount, 30000)
})

onUnmounted(() => {
  if (unreadCheckInterval) {
    clearInterval(unreadCheckInterval)
    unreadCheckInterval = null
  }
})

watch(
  () => userStore.isLoggedIn,
  () => {
    fetchUnreadCount()
  }
)
</script>

<style scoped>
.navbar {
  background-color: var(--bg-primary);
  padding: 12px 30px;
  box-shadow: 0 2px 10px var(--shadow-color);
  position: sticky;
  top: 0;
  z-index: 1000;
  transition: background-color 0.3s ease;
}

.nav-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1600px;
  margin: 0 auto;
  gap: 20px;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  flex-shrink: 0;
}

.logo-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background-color: var(--bg-tertiary);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border: 2px solid var(--accent-orange);
}

.logo-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.logo-text {
  font-size: 1.5rem;
  color: var(--text-primary);
  font-weight: bold;
  white-space: nowrap;
  transition: color 0.3s ease;
}

.search-section {
  display: flex;
  align-items: center;
  flex: 1;
  max-width: 300px;
  min-width: 200px;
}

.search-box {
  display: flex;
  align-items: center;
  background-color: var(--bg-input);
  padding: 10px 16px;
  border-radius: 25px;
  gap: 8px;
  transition: all 0.3s ease;
  width: 100%;
}

.search-box:focus-within {
  background-color: var(--bg-input-focus);
  box-shadow: 0 0 0 3px var(--shadow-color);
}

.search-icon {
  font-size: 1.2rem;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.3s ease;
}

.search-icon:hover {
  color: var(--text-primary);
  transform: scale(1.1);
}

.search-input {
  border: none;
  background: transparent;
  font-size: 0.95rem;
  color: var(--text-primary);
  width: 100%;
  outline: none;
  min-width: 0;
  transition: color 0.3s ease;
}

.search-input::placeholder {
  color: var(--text-tertiary);
}

.nav-menu {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: nowrap;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
  padding: 8px 12px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  min-width: 0;
}

.nav-item:hover {
  background-color: var(--bg-hover);
  transform: translateY(-2px);
}

.nav-item.active {
  background-color: var(--bg-hover);
}

.nav-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.4rem;
  position: relative;
  flex-shrink: 0;
}

.home-icon {
  background-color: var(--accent-light-blue);
}

.paws-icon {
  background-color: var(--bg-tertiary);
}

.shop-icon {
  background-color: var(--accent-peach);
}

.video-icon {
  background-color: var(--accent-purple);
}

.cart-icon {
  background-color: var(--accent-light-blue);
}

.cart-badge {
  position: absolute;
  top: -3px;
  right: -3px;
  background-color: var(--accent-orange);
  color: white;
  font-size: 0.65rem;
  font-weight: bold;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid var(--bg-primary);
}

.messages-item {
  position: relative;
}

.messages-icon {
  position: relative;
  background-color: var(--accent-peach);
}

.support-icon {
  background-color: var(--accent-light-blue);
}

.messages-badge {
  position: absolute;
  top: -3px;
  right: -3px;
  background-color: var(--accent-orange);
  color: white;
  font-size: 0.65rem;
  font-weight: bold;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid var(--bg-primary);
}

.user-icon {
  background-color: var(--bg-tertiary);
}

.nav-text {
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  transition: color 0.3s ease;
}

.nav-item-dropdown {
  position: relative;
}

.dropdown-toggle {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 8px;
}

.user-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.dropdown-arrow {
  font-size: 0.7rem;
  color: var(--text-secondary);
}

.dropdown-menu {
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 5px;
  background-color: var(--bg-card);
  border-radius: 12px;
  box-shadow: 0 8px 30px var(--shadow-color);
  min-width: 160px;
  z-index: 1001;
  overflow: hidden;
  border: 2px solid var(--border-color);
  transition: background-color 0.3s ease, border-color 0.3s ease;
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: all 0.2s ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  color: var(--text-primary);
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.dropdown-item:hover {
  background-color: var(--bg-hover);
}

.dropdown-icon {
  font-size: 1.1rem;
}

.dropdown-divider {
  height: 1px;
  background-color: var(--border-color);
  margin: 4px 0;
  transition: background-color 0.3s ease;
}

.logout-item {
  color: var(--accent-orange);
}

.logout-item:hover {
  background-color: var(--accent-orange);
  color: #fff;
}

@media (max-width: 1200px) {
  .nav-container {
    flex-wrap: wrap;
    gap: 15px;
  }
  
  .search-section {
    order: 3;
    width: 100%;
    max-width: none;
    flex: none;
  }
  
  .nav-menu {
    order: 2;
    justify-content: center;
    flex-wrap: wrap;
  }
  
  .logo-section {
    order: 1;
  }
}

@media (max-width: 768px) {
  .navbar {
    padding: 10px 15px;
  }
  
  .logo-icon {
    width: 40px;
    height: 40px;
  }
  
  .logo-text {
    font-size: 1.2rem;
  }
  
  .nav-menu {
    gap: 5px;
  }
  
  .nav-item {
    padding: 6px 8px;
  }
  
  .nav-icon {
    width: 35px;
    height: 35px;
    font-size: 1.2rem;
  }
  
  .nav-text {
    font-size: 0.8rem;
  }
  
  .search-input {
    font-size: 0.85rem;
  }
  
  .search-box {
    padding: 8px 12px;
  }
  
  .dropdown-menu {
    position: fixed;
    top: auto;
    right: 10px;
    transform: translateX(0);
  }
}
</style>
