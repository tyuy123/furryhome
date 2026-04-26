<template>
  <div class="user-profile-page">
    <div v-if="loading" class="loading-page">
      <div class="loading-spinner"></div>
      <span>加载中...</span>
    </div>
    
    <div v-else-if="error" class="error-page">
      <div class="error-icon">😢</div>
      <p class="error-text">{{ error }}</p>
      <button class="btn btn-primary" @click="backToList">返回</button>
    </div>
    
    <div v-else class="user-profile-container">
      <div class="profile-header" :style="headerStyle">
        <div class="profile-background" v-if="userInfo?.background_url">
          <img 
            :src="getImageUrl(userInfo.background_url)" 
            :alt="'背景图'" 
            class="background-img" 
          />
        </div>
        <div v-else class="default-background"></div>
        
        <div class="avatar-section">
          <div class="avatar-wrapper">
            <img 
              v-if="userInfo?.avatar_url" 
              :src="getImageUrl(userInfo.avatar_url)" 
              :alt="userInfo?.nickname" 
              class="avatar-img" 
            />
            <div class="avatar-placeholder" v-else>
              <span class="avatar-text">{{ getInitial() }}</span>
            </div>
          </div>
        </div>
        
        <div class="user-info-section">
          <h1 class="user-name">{{ userInfo?.nickname || userInfo?.username }}</h1>
          <p class="user-tagline" v-if="userInfo?.tagline">「{{ userInfo?.tagline }}」</p>
          <p class="user-bio" v-if="userInfo?.bio">{{ userInfo?.bio }}</p>
          <p class="user-location" v-if="userInfo?.city || userInfo?.province">
            📍 {{ userInfo?.province || '' }} {{ userInfo?.city || '' }}
          </p>
          
          <div class="user-stats">
            <div class="stat-item" @click="goUserContent">
              <span class="stat-value">{{ (userInfo?.pet_count || 0) + (userInfo?.video_count || 0) }}</span>
              <span class="stat-label">发布内容</span>
            </div>
            <div class="stat-item" @click="goFollowing">
              <span class="stat-value">{{ userInfo?.following_count || 0 }}</span>
              <span class="stat-label">关注</span>
            </div>
            <div class="stat-item" @click="goFollowers">
              <span class="stat-value">{{ userInfo?.follower_count || 0 }}</span>
              <span class="stat-label">粉丝</span>
            </div>
          </div>
          
          <div class="action-buttons" v-if="userStore.isLoggedIn">
            <button 
              class="btn btn-follow"
              :class="{ 'btn-following': isFollowing }"
              @click="toggleFollow"
              :disabled="followingLoading || userInfo?.is_self"
            >
              <span v-if="followingLoading">操作中...</span>
              <span v-else-if="userInfo?.is_self">自己</span>
              <span v-else-if="isFollowing">已关注</span>
              <span v-else>+ 关注</span>
            </button>
            <button class="btn btn-message" @click="sendMessage">
              💬 私信
            </button>
          </div>
        </div>
      </div>
      
      <div class="profile-content">
        <div class="tab-nav">
          <div 
            class="tab-item" 
            :class="{ active: activeTab === 'pets' }"
            @click="activeTab = 'pets'"
          >
            <span class="tab-icon">🐾</span>
            <span class="tab-text">TA的宠物</span>
            <span class="tab-count" v-if="userInfo?.pet_count && userInfo.pet_count > 0">
              {{ userInfo.pet_count }}
            </span>
          </div>
          <div 
            class="tab-item" 
            :class="{ active: activeTab === 'videos' }"
            @click="activeTab = 'videos'"
          >
            <span class="tab-icon">🎬</span>
            <span class="tab-text">TA的视频</span>
            <span class="tab-count" v-if="userInfo?.video_count && userInfo.video_count > 0">
              {{ userInfo.video_count }}
            </span>
          </div>
        </div>
        
        <div class="tab-content">
          <div v-if="activeTab === 'pets'" class="pets-tab">
            <div v-if="loadingPets" class="loading-container">
              <div class="loading-spinner"></div>
              <span>加载中...</span>
            </div>
            
            <div v-else-if="pets.length === 0" class="empty-section">
              <div class="empty-icon">🐱</div>
              <p class="empty-text">TA还没有上传宠物照片</p>
            </div>
            
            <div v-else class="pets-grid">
              <PetCard 
                v-for="pet in pets" 
                :key="pet.id" 
                :pet="pet" 
                @view-detail="goPetDetail"
              />
            </div>
          </div>
          
          <div v-else-if="activeTab === 'videos'" class="videos-tab">
            <div v-if="loadingVideos" class="loading-container">
              <div class="loading-spinner"></div>
              <span>加载中...</span>
            </div>
            
            <div v-else-if="videos.length === 0" class="empty-section">
              <div class="empty-icon">🎬</div>
              <p class="empty-text">TA还没有上传宠物视频</p>
            </div>
            
            <div v-else class="videos-grid">
              <VideoCard 
                v-for="video in videos" 
                :key="video.id" 
                :video="video" 
                @view-detail="goVideoDetail"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import PetCard from '@/components/PetCard.vue'
import VideoCard from '@/components/VideoCard.vue'
import { 
  getUserPublicProfile,
  followUser,
  unfollowUser,
} from '@/api/auth'
import { getPets } from '@/api/pet'
import { getVideos } from '@/api/video'
import { getImageUrl } from '@/utils'
import type { UserPublicProfile, Pet, Video } from '@/types'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const loading = ref(true)
const followingLoading = ref(false)
const error = ref<string | null>(null)
const userInfo = ref<UserPublicProfile | null>(null)
const isFollowing = ref(false)
const activeTab = ref<'pets' | 'videos'>('pets')
const loadingPets = ref(false)
const loadingVideos = ref(false)
const pets = ref<Pet[]>([])
const videos = ref<Video[]>([])

const userId = computed(() => {
  return Number(route.params.id) || 0
})

const defaultBackground = 'linear-gradient(135deg, #add8e6 0%, #87ceeb 50%, #6bb3d9 100%)'

const headerStyle = computed(() => {
  if (userInfo.value?.background_url) {
    return {}
  }
  return { background: defaultBackground }
})

const getInitial = () => {
  const name = userInfo.value?.nickname || userInfo.value?.username
  return name ? name.charAt(0).toUpperCase() : 'U'
}

const fetchUserInfo = async () => {
  if (!userId.value) {
    error.value = '用户不存在'
    loading.value = false
    return
  }
  
  loading.value = true
  error.value = null
  
  try {
    userInfo.value = await getUserPublicProfile(userId.value)
    isFollowing.value = userInfo.value.is_following
    
    if (activeTab.value === 'pets' && pets.value.length === 0) {
      fetchUserPets()
    } else if (activeTab.value === 'videos' && videos.value.length === 0) {
      fetchUserVideos()
    }
  } catch (err) {
    console.error('Failed to fetch user info:', err)
    error.value = '用户不存在或已被删除'
  } finally {
    loading.value = false
  }
}

const fetchUserPets = async () => {
  loadingPets.value = true
  try {
    const data = await getPets({
      skip: 0,
      limit: 50,
      owner_id: userId.value
    })
    pets.value = (data as unknown as Pet[]) || []
  } catch (error) {
    console.error('Failed to fetch user pets:', error)
    pets.value = []
  } finally {
    loadingPets.value = false
  }
}

const fetchUserVideos = async () => {
  loadingVideos.value = true
  try {
    const data = await getVideos({
      skip: 0,
      limit: 50,
      user_id: userId.value
    })
    videos.value = (data as unknown as Video[]) || []
  } catch (error) {
    console.error('Failed to fetch user videos:', error)
    videos.value = []
  } finally {
    loadingVideos.value = false
  }
}

const toggleFollow = async () => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  
  if (!userInfo.value) return
  
  followingLoading.value = true
  try {
    if (isFollowing.value) {
      await unfollowUser(userInfo.value.id)
      isFollowing.value = false
      if (userInfo.value.follower_count > 0) {
        userInfo.value.follower_count--
      }
    } else {
      await followUser(userInfo.value.id)
      isFollowing.value = true
      userInfo.value.follower_count++
    }
  } catch (error) {
    console.error('Failed to toggle follow:', error)
    alert('操作失败，请稍后重试')
  } finally {
    followingLoading.value = false
  }
}

const sendMessage = () => {
  if (!userStore.isLoggedIn) {
    router.push({ path: '/login', query: { redirect: route.fullPath } })
    return
  }
  
  if (userInfo.value?.is_self) {
    return
  }
  
  if (userId.value) {
    router.push({ path: '/messages', query: { userId: userId.value.toString() } })
  }
}

const goUserContent = () => {
  if (userInfo.value?.pet_count && userInfo.value.pet_count > 0) {
    activeTab.value = 'pets'
  } else if (userInfo.value?.video_count && userInfo.value.video_count > 0) {
    activeTab.value = 'videos'
  }
}

const goFollowing = () => {
  router.push(`/social/users/${userId.value}/following`)
}

const goFollowers = () => {
  router.push(`/social/users/${userId.value}/followers`)
}

const goPetDetail = (petId: number) => {
  router.push(`/pets/${petId}`)
}

const goVideoDetail = (videoId: number) => {
  router.push(`/videos/${videoId}`)
}

const backToList = () => {
  router.back()
}

watch(() => activeTab.value, (newTab) => {
  if (newTab === 'pets' && pets.value.length === 0) {
    fetchUserPets()
  } else if (newTab === 'videos' && videos.value.length === 0) {
    fetchUserVideos()
  }
})

watch(userId, () => {
  pets.value = []
  videos.value = []
  userInfo.value = null
  error.value = null
  isFollowing.value = false
  fetchUserInfo()
})

onMounted(() => {
  fetchUserInfo()
})
</script>

<style scoped>
.user-profile-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #fffaf0 0%, #fff8e6 50%, #ffe4b5 100%);
  padding: 0;
}

.loading-page,
.error-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  gap: 20px;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f0f0f0;
  border-top-color: #add8e6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.error-icon {
  font-size: 4rem;
}

.error-text {
  font-size: 1.2rem;
  color: #666;
  margin: 0;
}

.user-profile-container {
  max-width: 1000px;
  margin: 0 auto;
}

.profile-header {
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 0 0 20px 20px;
  margin-bottom: 30px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: none;
  overflow: hidden;
  position: relative;
}

.profile-background {
  width: 100%;
  height: 200px;
  position: relative;
  overflow: hidden;
}

.background-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.default-background {
  width: 100%;
  height: 200px;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 50%, #6bb3d9 100%);
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  margin-top: -60px;
  z-index: 10;
}

.avatar-wrapper {
  position: relative;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  overflow: hidden;
  border: 4px solid #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #add8e6, #87ceeb);
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-size: 2.5rem;
  font-weight: bold;
  color: #5c3a21;
}

.user-info-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 20px 30px 30px;
}

.user-name {
  font-size: 1.5rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
}

.user-tagline {
  font-size: 0.95rem;
  color: #87ceeb;
  font-style: italic;
  margin: 0;
}

.user-bio {
  font-size: 0.9rem;
  color: #8b7355;
  margin: 0;
  line-height: 1.6;
  text-align: center;
  max-width: 600px;
}

.user-location {
  font-size: 0.85rem;
  color: #999;
  margin: 0;
}

.user-stats {
  display: flex;
  gap: 30px;
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px dashed #f5deb3;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  cursor: pointer;
  transition: transform 0.3s ease;
}

.stat-item:hover {
  transform: translateY(-2px);
}

.stat-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #5c3a21;
}

.stat-label {
  font-size: 0.85rem;
  color: #8b7355;
}

.action-buttons {
  display: flex;
  gap: 15px;
  margin-top: 20px;
}

.btn {
  padding: 10px 24px;
  font-size: 0.95rem;
  font-weight: 600;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-family: inherit;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-primary {
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  color: #5c3a21;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(135, 206, 235, 0.4);
}

.btn-follow {
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  color: #5c3a21;
  border: 2px solid transparent;
}

.btn-follow:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(135, 206, 235, 0.4);
}

.btn-following {
  background: #f5f5f5;
  color: #666;
  border: 2px solid #ddd;
}

.btn-following:hover:not(:disabled) {
  background: #fff;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.1);
}

.btn-message {
  background: white;
  color: #5c3a21;
  border: 2px solid #87ceeb;
}

.btn-message:hover:not(:disabled) {
  background: #f0f8ff;
  transform: translateY(-2px);
}

.profile-content {
  background: white;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 3px solid #f5deb3;
  margin: 0 20px 20px;
}

.tab-nav {
  display: flex;
  border-bottom: 2px solid #f5deb3;
  background: #fffaf0;
}

.tab-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 15px 30px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  border-bottom: 3px solid transparent;
}

.tab-item:hover {
  background: #ffe4b5;
}

.tab-item.active {
  background: white;
  border-bottom-color: #87ceeb;
}

.tab-icon {
  font-size: 1.2rem;
}

.tab-text {
  font-size: 1rem;
  font-weight: 600;
  color: #5c3a21;
}

.tab-count {
  background: #ff6b6b;
  color: white;
  font-size: 0.75rem;
  padding: 2px 8px;
  border-radius: 10px;
  font-weight: bold;
}

.tab-content {
  padding: 30px;
}

.loading-container,
.empty-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  gap: 15px;
}

.empty-icon {
  font-size: 4rem;
}

.empty-text {
  font-size: 1.1rem;
  color: #8b7355;
  margin: 0;
}

.pets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 25px;
}

.videos-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 25px;
}

@media (max-width: 768px) {
  .profile-content {
    margin: 0 10px 10px;
  }
  
  .profile-background {
    height: 150px;
  }
  
  .default-background {
    height: 150px;
  }
  
  .avatar-section {
    margin-top: -50px;
  }
  
  .avatar-wrapper {
    width: 100px;
    height: 100px;
  }
  
  .user-info-section {
    padding: 15px 20px 25px;
  }
  
  .user-stats {
    flex-wrap: wrap;
    justify-content: center;
    gap: 20px;
  }
  
  .action-buttons {
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .tab-nav {
    flex-wrap: wrap;
  }
  
  .tab-item {
    flex: 1;
    justify-content: center;
    padding: 12px 15px;
  }
  
  .pets-grid,
  .videos-grid {
    grid-template-columns: 1fr;
    gap: 15px;
  }
}
</style>
