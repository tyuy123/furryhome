<template>
  <div class="follow-list-page">
    <div v-if="loading" class="loading-page">
      <div class="loading-spinner"></div>
      <span>加载中...</span>
    </div>
    
    <div v-else class="follow-list-container">
      <div class="page-header">
        <button class="btn-back" @click="goBack">
          ← 返回
        </button>
        <h1 class="page-title">{{ pageTitle }}</h1>
        <div class="header-spacer"></div>
      </div>
      
      <div v-if="!loading && users.length === 0" class="empty-section">
        <div class="empty-icon">{{ isFollowing ? '👥' : '💕' }}</div>
        <p class="empty-text">{{ emptyText }}</p>
        <button v-if="!isOwner" class="btn btn-primary" @click="goExplore">
          去发现更多用户
        </button>
      </div>
      
      <div v-else class="users-grid">
        <div 
          v-for="user in users" 
          :key="user.id" 
          class="user-card"
          @click="goUserProfile(user.id)"
        >
          <div class="user-avatar" @click.stop="goUserProfile(user.id)">
            <img 
              v-if="user.avatar_url" 
              :src="getImageUrl(user.avatar_url)" 
              :alt="user.nickname || user.username" 
              class="avatar-img" 
            />
            <div class="avatar-placeholder" v-else>
              <span class="avatar-text">{{ getInitial(user) }}</span>
            </div>
          </div>
          
          <div class="user-info" @click.stop="goUserProfile(user.id)">
            <h3 class="user-name">{{ user.nickname || user.username }}</h3>
            <p class="user-bio" v-if="user.bio">{{ user.bio }}</p>
            <div class="user-stats">
              <span class="stat">关注 {{ user.following_count }}</span>
              <span class="stat">粉丝 {{ user.follower_count }}</span>
            </div>
          </div>
          
          <div class="user-actions">
            <template v-if="userStore.isLoggedIn && userStore.userInfo?.id !== user.id">
              <button 
                class="btn btn-follow"
                :class="{ 'btn-following': user.is_following }"
                @click.stop="toggleFollow(user)"
                :disabled="followingLoading"
              >
                <span v-if="followingLoading">...</span>
                <span v-else-if="user.is_following">已关注</span>
                <span v-else>+ 关注</span>
              </button>
            </template>
          </div>
        </div>
      </div>
      
      <div v-if="hasMore && !loading" class="load-more-section">
        <button class="btn btn-secondary" @click="loadMore" :disabled="loadingMore">
          {{ loadingMore ? '加载中...' : '加载更多' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { 
  getMyFollowing, 
  getMyFollowers, 
  getUserFollowing, 
  getUserFollowers,
  followUser,
  unfollowUser
} from '@/api/auth'
import { getImageUrl } from '@/utils'
import type { FollowUser } from '@/types'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const loadingMore = ref(false)
const followingLoading = ref(false)
const users = ref<FollowUser[]>([])
const skip = ref(0)
const limit = 20
const hasMore = ref(true)

const pageType = computed(() => {
  const path = route.path
  if (path.includes('/following')) return 'following'
  if (path.includes('/followers')) return 'followers'
  return 'following'
})

const isMyPage = computed(() => {
  return route.path.startsWith('/social/me/')
})

const userId = computed(() => {
  if (isMyPage.value) return userStore.userInfo?.id
  const match = route.path.match(/\/social\/users\/(\d+)/)
  return match ? Number(match[1]) : undefined
})

const isOwner = computed(() => {
  return isMyPage.value || (userStore.isLoggedIn && userStore.userInfo?.id === userId.value)
})

const isFollowing = computed(() => pageType.value === 'following')

const pageTitle = computed(() => {
  if (isMyPage.value) {
    return isFollowing.value ? '我的关注' : '我的粉丝'
  }
  return isFollowing.value ? 'TA的关注' : 'TA的粉丝'
})

const emptyText = computed(() => {
  if (isOwner.value) {
    return isFollowing.value ? '你还没有关注任何人，快去发现感兴趣的用户吧！' : '你还没有粉丝，快去分享你的宠物吧！'
  }
  return isFollowing.value ? 'TA还没有关注任何人' : 'TA还没有粉丝'
})

const getInitial = (user: FollowUser) => {
  const name = user.nickname || user.username
  return name ? name.charAt(0).toUpperCase() : 'U'
}

const fetchUsers = async (isLoadMore = false) => {
  if (!isLoadMore) {
    loading.value = true
    users.value = []
    skip.value = 0
    hasMore.value = true
  } else {
    loadingMore.value = true
  }
  
  try {
    let data
    if (isMyPage.value) {
      if (isFollowing.value) {
        data = await getMyFollowing({ skip: skip.value, limit })
      } else {
        data = await getMyFollowers({ skip: skip.value, limit })
      }
    } else if (userId.value) {
      if (isFollowing.value) {
        data = await getUserFollowing(userId.value, { skip: skip.value, limit })
      } else {
        data = await getUserFollowers(userId.value, { skip: skip.value, limit })
      }
    }
    
    if (data && Array.isArray(data)) {
      if (isLoadMore) {
        users.value = [...users.value, ...data]
      } else {
        users.value = data
      }
      hasMore.value = data.length >= limit
      skip.value += data.length
    } else {
      hasMore.value = false
    }
  } catch (error) {
    console.error('Failed to fetch follow list:', error)
    hasMore.value = false
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

const loadMore = () => {
  if (hasMore.value && !loadingMore.value) {
    fetchUsers(true)
  }
}

const toggleFollow = async (user: FollowUser) => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  
  followingLoading.value = true
  try {
    if (user.is_following) {
      await unfollowUser(user.id)
      user.is_following = false
      if (user.follower_count > 0) {
        user.follower_count--
      }
    } else {
      await followUser(user.id)
      user.is_following = true
      user.follower_count++
    }
  } catch (error) {
    console.error('Failed to toggle follow:', error)
    alert('操作失败，请稍后重试')
  } finally {
    followingLoading.value = false
  }
}

const goUserProfile = (id: number) => {
  router.push(`/users/${id}`)
}

const goBack = () => {
  router.back()
}

const goExplore = () => {
  router.push('/')
}

watch([pageType, isMyPage, userId], () => {
  fetchUsers()
})

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
.follow-list-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #fffaf0 0%, #fff8e6 50%, #ffe4b5 100%);
  padding: 20px;
}

.loading-page {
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

.follow-list-container {
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 25px;
  padding: 15px 20px;
  background: white;
  border-radius: 15px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
  border: 2px solid #f5deb3;
}

.btn-back {
  background: none;
  border: none;
  color: #5c3a21;
  font-size: 1rem;
  cursor: pointer;
  padding: 8px 16px;
  border-radius: 8px;
  transition: all 0.3s ease;
  font-family: inherit;
}

.btn-back:hover {
  background: #fff8e6;
}

.page-title {
  font-size: 1.3rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
}

.header-spacer {
  width: 70px;
}

.empty-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  background: white;
  border-radius: 15px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
  border: 2px solid #f5deb3;
  gap: 20px;
}

.empty-icon {
  font-size: 4rem;
}

.empty-text {
  font-size: 1.1rem;
  color: #8b7355;
  margin: 0;
  text-align: center;
}

.btn {
  padding: 12px 28px;
  font-size: 0.95rem;
  font-weight: 600;
  border: none;
  border-radius: 25px;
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

.btn-secondary {
  background: white;
  color: #5c3a21;
  border: 2px solid #87ceeb;
}

.btn-secondary:hover:not(:disabled) {
  background: #f0f8ff;
}

.users-grid {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.user-card {
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 18px 20px;
  background: white;
  border-radius: 15px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
  border: 2px solid #f5deb3;
  cursor: pointer;
  transition: all 0.3s ease;
}

.user-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  border-color: #87ceeb;
}

.user-avatar {
  flex-shrink: 0;
  cursor: pointer;
}

.avatar-img {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid #f5deb3;
}

.avatar-placeholder {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: linear-gradient(135deg, #add8e6, #87ceeb);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid #f5deb3;
}

.avatar-text {
  font-size: 1.5rem;
  font-weight: bold;
  color: #5c3a21;
}

.user-info {
  flex: 1;
  min-width: 0;
}

.user-name {
  font-size: 1.1rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 4px 0;
}

.user-bio {
  font-size: 0.9rem;
  color: #8b7355;
  margin: 0 0 6px 0;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-stats {
  display: flex;
  gap: 15px;
}

.stat {
  font-size: 0.85rem;
  color: #999;
}

.user-actions {
  flex-shrink: 0;
}

.btn-follow {
  padding: 8px 20px;
  font-size: 0.9rem;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  color: #5c3a21;
  border: 2px solid transparent;
  border-radius: 20px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  font-family: inherit;
}

.btn-follow:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(135, 206, 235, 0.4);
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

.load-more-section {
  display: flex;
  justify-content: center;
  padding: 30px 0;
}

@media (max-width: 768px) {
  .follow-list-page {
    padding: 10px;
  }
  
  .page-header {
    padding: 12px 15px;
  }
  
  .page-title {
    font-size: 1.1rem;
  }
  
  .user-card {
    flex-wrap: wrap;
    padding: 15px;
  }
  
  .user-info {
    flex: 1;
    min-width: 150px;
  }
  
  .user-actions {
    width: 100%;
    margin-top: 10px;
    display: flex;
    justify-content: center;
  }
  
  .btn-follow {
    width: 100%;
    max-width: 200px;
  }
}
</style>
