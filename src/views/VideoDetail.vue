<template>
  <div class="video-detail-page">
    <div class="page-header">
      <button class="btn btn-back" @click="goBack">← {{ t('common.back') }}</button>
    </div>
    
    <div v-if="loading" class="loading-container">
      <div class="loading-spinner"></div>
      <span>{{ t('common.loading') }}</span>
    </div>
    
    <div v-else-if="video" class="video-detail">
      <div class="video-player-section">
        <div class="video-player">
          <video 
            v-if="video.video_url" 
            :src="getVideoUrl(video.video_url)" 
            controls 
            class="main-video"
            @play="handlePlay"
          >
            您的浏览器不支持视频播放。
          </video>
          <div v-else class="no-video-placeholder">
            <span class="no-video-icon">🎬</span>
            <span class="no-video-text">视频不可用</span>
          </div>
        </div>
        
        <div class="video-status-badge" :class="video.status">
          {{ getStatusText(video.status) }}
        </div>
      </div>
      
      <div class="video-info-section">
        <div class="video-header">
          <h1 class="video-title">{{ video.title }}</h1>
          
          <div class="video-stats">
            <div class="stat-item">
              <span class="stat-icon">🔥</span>
              <span class="stat-text">{{ video.heat_score }} 热度</span>
            </div>
            <div class="stat-item">
              <span class="stat-icon">👁️</span>
              <span class="stat-text">{{ video.views_count }} {{ t('video.views') }}</span>
            </div>
            
            <div class="stat-item like-item" @click="toggleLike">
              <span class="stat-icon" :class="{ liked: video.is_liked }">
                {{ video.is_liked ? '❤️' : '🤍' }}
              </span>
              <span class="stat-text">{{ video.likes_count }}</span>
            </div>
          </div>
        </div>
        
        <div class="video-meta">
          <div class="author-info" v-if="video.user">
            <div class="author-avatar">
              {{ (video.user.nickname || video.user.username || 'U')[0].toUpperCase() }}
            </div>
            <div class="author-detail">
              <span class="author-name">
                {{ video.user.nickname || video.user.username }}
              </span>
              <span class="upload-time">
                {{ formatDate(video.created_at) }}
              </span>
            </div>
          </div>
        </div>
        
        <div v-if="video.description" class="video-description">
          <p>{{ video.description }}</p>
        </div>
        
        <div v-if="video.status === 'rejected' && video.review_comment" class="review-rejected">
          <div class="rejected-header">
            <span class="rejected-icon">⚠️</span>
            <span class="rejected-title">审核未通过</span>
          </div>
          <p class="rejected-comment">{{ video.review_comment }}</p>
        </div>
        
        <div v-if="video.status === 'pending'" class="review-pending">
          <span class="pending-icon">⏳</span>
          <span class="pending-text">{{ t('video.waitForReview') }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { getVideoById, likeVideo, unlikeVideo } from '@/api/video'
import type { Video } from '@/types'

const router = useRouter()
const route = useRoute()
const { t } = useI18n()
const userStore = useUserStore()

const video = ref<Video | null>(null)
const loading = ref(true)
const liked = ref(false)

const videoId = computed(() => parseInt(route.params.id as string))

const goBack = () => {
  router.back()
}

const getVideoUrl = (url: string) => {
  if (url.startsWith('http')) {
    return url
  }
  return url
}

const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    'pending': t('video.reviewPending'),
    'approved': t('video.reviewApproved'),
    'rejected': t('video.reviewRejected')
  }
  return statusMap[status] || status
}

const formatDate = (dateStr?: string) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString()
}

const handlePlay = () => {
}

const toggleLike = async () => {
  if (!userStore.isLoggedIn) {
    alert(t('error.unauthorized'))
    router.push('/login')
    return
  }
  
  if (!video.value) return
  
  try {
    let result
    if (video.value.is_liked) {
      result = await unlikeVideo(videoId.value)
      video.value.is_liked = false
    } else {
      result = await likeVideo(videoId.value)
      video.value.is_liked = true
    }
    
    if (result) {
      video.value.likes_count = result.likes_count
      video.value.heat_score = result.heat_score
    }
  } catch (error) {
    console.error('Toggle like failed:', error)
  }
}

const fetchVideoDetail = async () => {
  loading.value = true
  
  try {
    const data = await getVideoById(videoId.value)
    video.value = data as unknown as Video
  } catch (error) {
    console.error('Failed to fetch video:', error)
    alert(t('video.videoNotFound'))
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchVideoDetail()
})
</script>

<style scoped>
.video-detail-page {
  padding: 40px;
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 30px;
}

.btn {
  padding: 10px 20px;
  font-size: 1rem;
  font-weight: bold;
  border: none;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-back {
  background-color: #f0f0f0;
  color: #666;
}

.btn-back:hover {
  background-color: #e0e0e0;
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  color: #999;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f0f0f0;
  border-top-color: #add8e6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 20px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.video-detail {
  background-color: white;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.video-player-section {
  position: relative;
  background-color: #000;
}

.video-player {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 400px;
}

.main-video {
  width: 100%;
  max-height: 500px;
  object-fit: contain;
}

.no-video-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
  color: #666;
}

.no-video-icon {
  font-size: 4rem;
}

.no-video-text {
  font-size: 1.2rem;
}

.video-status-badge {
  position: absolute;
  top: 15px;
  right: 15px;
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: bold;
  color: white;
}

.video-status-badge.pending {
  background-color: #ff9800;
}

.video-status-badge.approved {
  background-color: #4caf50;
}

.video-status-badge.rejected {
  background-color: #f44336;
}

.video-info-section {
  padding: 30px;
}

.video-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
}

.video-title {
  font-size: 1.8rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
  flex: 1;
}

.video-stats {
  display: flex;
  gap: 20px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #8b7355;
  font-size: 0.95rem;
}

.like-item {
  cursor: pointer;
  transition: transform 0.2s ease;
}

.like-item:hover {
  transform: scale(1.1);
}

.stat-icon {
  font-size: 1.3rem;
}

.stat-icon.liked {
  animation: heartBeat 0.3s ease;
}

@keyframes heartBeat {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.3);
  }
  100% {
    transform: scale(1);
  }
}

.video-meta {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.author-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.author-avatar {
  width: 45px;
  height: 45px;
  border-radius: 50%;
  background-color: #add8e6;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #5c3a21;
  font-weight: bold;
  font-size: 1.2rem;
}

.author-detail {
  display: flex;
  flex-direction: column;
}

.author-name {
  font-weight: 600;
  color: #5c3a21;
}

.upload-time {
  font-size: 0.85rem;
  color: #999;
}

.video-description {
  padding: 20px;
  background-color: #fffaf0;
  border-radius: 10px;
  margin-bottom: 20px;
}

.video-description p {
  margin: 0;
  color: #8b7355;
  line-height: 1.6;
}

.review-pending {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 15px 20px;
  background-color: #fff3e0;
  border-radius: 10px;
  color: #e65100;
}

.pending-icon {
  font-size: 1.3rem;
}

.review-rejected {
  padding: 20px;
  background-color: #ffebee;
  border-radius: 10px;
  margin-bottom: 20px;
}

.rejected-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.rejected-icon {
  font-size: 1.3rem;
}

.rejected-title {
  font-weight: bold;
  color: #c62828;
}

.rejected-comment {
  margin: 0;
  color: #555;
  padding-left: 30px;
}

@media (max-width: 768px) {
  .video-detail-page {
    padding: 20px;
  }
  
  .video-info-section {
    padding: 20px;
  }
  
  .video-header {
    flex-direction: column;
    gap: 15px;
  }
  
  .video-title {
    font-size: 1.4rem;
  }
  
  .video-player {
    min-height: 250px;
  }
}
</style>
