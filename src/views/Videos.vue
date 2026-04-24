<template>
  <div class="videos-page">
    <div class="page-header">
      <h1 class="page-title">{{ t('video.pageTitle') }}</h1>
      <button 
        v-if="userStore.isLoggedIn" 
        class="btn btn-primary upload-btn" 
        @click="goUpload"
      >
        <span>📤</span> {{ t('video.uploadNew') }}
      </button>
    </div>
    
    <div class="videos-content">
      <div v-if="loading" class="loading-container">
        <div class="loading-spinner"></div>
        <span>{{ t('common.loading') }}</span>
      </div>
      
      <div v-else-if="videos.length === 0" class="empty-container">
        <div class="empty-icon">🎬</div>
        <p class="empty-text">{{ t('video.noVideo') }}</p>
      </div>
      
      <div v-else class="videos-grid">
        <div 
          v-for="video in videos" 
          :key="video.id" 
          class="video-card"
          @click="goDetail(video.id)"
          @mouseenter="handleMouseEnter(video.id)"
          @mouseleave="handleMouseLeave(video.id)"
        >
          <div class="video-thumbnail">
            <template v-if="hasVideo(video)">
              <video
                :ref="el => setVideoRef(el, video.id)"
                :src="getVideoUrl(video.video_url)"
                class="preview-video"
                muted
                playsinline
                preload="metadata"
                @timeupdate="handleTimeUpdate($event, video.id)"
                class="video-visible"
              >
                您的浏览器不支持视频播放。
              </video>
            </template>
            <img 
              v-else
              :src="getThumbnail(video)" 
              :alt="video.title" 
              class="thumbnail-img"
            />
            <div class="video-overlay" :class="{ 'overlay-hidden': isPlaying(video.id) || (hasVideo(video) && !video.thumbnail_url) }">
              <span class="play-icon">▶</span>
            </div>
            <div class="video-status" :class="video.status">
              {{ getStatusText(video.status) }}
            </div>
            <div class="heat-badge">
              <span class="heat-icon">🔥</span>
              <span class="heat-value">{{ video.heat_score }}</span>
            </div>
            <div v-if="hasVideo(video) && isPlaying(video.id) && showProgress(video.id)" class="progress-bar">
              <div class="progress-fill" :style="{ width: getProgress(video.id) + '%' }"></div>
            </div>
          </div>
          
          <div class="video-info">
            <h3 class="video-title">{{ video.title }}</h3>
            <p v-if="video.description" class="video-desc">{{ truncateText(video.description, 50) }}</p>
            
            <div class="video-meta">
              <div class="meta-item">
                <span class="meta-icon">👤</span>
                <span class="meta-text">{{ video.user?.nickname || video.user?.username || 'Unknown' }}</span>
              </div>
              <div class="meta-item">
                <span class="meta-icon">👁️</span>
                <span class="meta-text">{{ video.views_count }}</span>
              </div>
              <div class="meta-item">
                <span class="meta-icon">❤️</span>
                <span class="meta-text">{{ video.likes_count }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div v-if="hasMore" class="load-more">
        <button 
          class="btn btn-secondary" 
          @click="loadMore"
          :disabled="loadingMore"
        >
          <span v-if="loadingMore">{{ t('common.loading') }}</span>
          <span v-else>{{ t('common.loading') }}...</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { getVideos } from '@/api/video'
import type { Video } from '@/types'
import { getImageUrl } from '@/utils'

const router = useRouter()
const { t } = useI18n()
const userStore = useUserStore()

const videos = ref<Video[]>([])
const loading = ref(true)
const loadingMore = ref(false)
const skip = ref(0)
const limit = ref(12)
const total = ref(0)

const videoRefs = ref<Map<number, HTMLVideoElement>>(new Map())
const playingVideos = ref<Set<number>>(new Set())
const progressVideos = ref<Map<number, number>>(new Map())
const MAX_PLAY_SECONDS = 5

const hasMore = computed(() => skip.value < total.value)

const getVideoUrl = (url: string): string => {
  if (url.startsWith('http')) {
    return url
  }
  return url
}

const hasVideo = (video: Video): boolean => {
  return !!video.video_url
}

const isPlaying = (videoId: number): boolean => {
  return playingVideos.value.has(videoId)
}

const showProgress = (videoId: number): boolean => {
  return progressVideos.value.has(videoId)
}

const getProgress = (videoId: number): number => {
  return progressVideos.value.get(videoId) || 0
}

const getThumbnail = (video: Video) => {
  if (video.thumbnail_url) {
    return getImageUrl(video.thumbnail_url)
  }
  const seed = video.id % 10
  const cachedImages = [
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20sleeping%20cat%20close%20up%20photo&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20happy%20golden%20retriever%20dog%20running%20in%20grass&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20hamster%20holding%20food%20close%20up&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20rabbit%20sitting%20in%20grass&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cozy%20soft%20cat%20bed%20round%20shape&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=premium%20dog%20food%20bag%20with%20dog%20image&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20toys%20balls%20and%20chew%20toys&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20puppy%20labrador%20close%20up&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20fluffy%20white%20kitten%20playing&image_size=square',
    'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20parrot%20colorful%20bird&image_size=square'
  ]
  return cachedImages[seed]
}

const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    'pending': t('video.reviewPending'),
    'approved': t('video.reviewApproved'),
    'rejected': t('video.reviewRejected')
  }
  return statusMap[status] || status
}

const truncateText = (text: string, maxLength: number) => {
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

const setVideoRef = (el: unknown, videoId: number) => {
  if (el instanceof HTMLVideoElement) {
    videoRefs.value.set(videoId, el)
  }
}

const handleMouseEnter = async (videoId: number) => {
  const videoEl = videoRefs.value.get(videoId)
  if (!videoEl) return
  
  playingVideos.value.add(videoId)
  progressVideos.value.set(videoId, 0)
  
  try {
    videoEl.currentTime = 0
    await videoEl.play()
  } catch (error) {
    console.warn('Failed to play video preview:', error)
  }
}

const handleMouseLeave = (videoId: number) => {
  stopPlayback(videoId)
}

const stopPlayback = (videoId: number) => {
  const videoEl = videoRefs.value.get(videoId)
  if (videoEl) {
    videoEl.pause()
    videoEl.currentTime = 0
  }
  
  playingVideos.value.delete(videoId)
  progressVideos.value.delete(videoId)
}

const handleTimeUpdate = (event: Event, videoId: number) => {
  const videoEl = event.target as HTMLVideoElement
  if (!playingVideos.value.has(videoId)) return
  
  const currentTime = videoEl.currentTime
  const progress = Math.min((currentTime / MAX_PLAY_SECONDS) * 100, 100)
  progressVideos.value.set(videoId, progress)
  
  if (currentTime >= MAX_PLAY_SECONDS) {
    stopPlayback(videoId)
  }
}

const fetchVideos = async (isLoadMore = false) => {
  if (isLoadMore) {
    loadingMore.value = true
  } else {
    loading.value = true
  }
  
  try {
    const data = await getVideos({
      skip: isLoadMore ? skip.value : 0,
      limit: limit.value,
      sort_by: 'heat'
    })
    
    const videoList = (data as unknown as Video[]) || []
    
    if (isLoadMore) {
      videos.value = [...videos.value, ...videoList]
    } else {
      videos.value = videoList
    }
    
    skip.value += videoList.length
    
  } catch (error) {
    console.error('Failed to fetch videos:', error)
    videos.value = []
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

const loadMore = () => {
  fetchVideos(true)
}

const goDetail = (videoId: number) => {
  router.push(`/videos/${videoId}`)
}

const goUpload = () => {
  router.push('/video-upload')
}

onMounted(() => {
  fetchVideos()
})

onUnmounted(() => {
  videoRefs.value.forEach((video) => {
    video.pause()
  })
})
</script>

<style scoped>
.videos-page {
  padding: 40px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 40px;
}

.page-title {
  font-size: 2.5rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
}

.btn {
  padding: 12px 30px;
  font-size: 1.1rem;
  font-weight: bold;
  border: none;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary {
  background-color: #add8e6;
  color: #5c3a21;
}

.btn-primary:hover {
  background-color: #87ceeb;
  transform: translateY(-2px);
}

.btn-secondary {
  background-color: #ffdab9;
  color: #5c3a21;
}

.btn-secondary:hover {
  background-color: #ffcba4;
}

.upload-btn {
  display: flex;
  align-items: center;
  gap: 8px;
}

.loading-container,
.empty-container {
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

.empty-icon {
  font-size: 5rem;
  margin-bottom: 20px;
}

.empty-text {
  font-size: 1.2rem;
}

.videos-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 30px;
}

.video-card {
  background-color: white;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s ease;
}

.video-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
}

.video-thumbnail {
  position: relative;
  width: 100%;
  padding-top: 56.25%;
  background-color: #1a1a2e;
  overflow: hidden;
}

.thumbnail-img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
  transition: opacity 0.3s ease;
}

.preview-video {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
  opacity: 1;
  transition: opacity 0.3s ease;
}

.preview-video.video-visible {
  opacity: 1;
}

.video-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.video-overlay.overlay-hidden {
  opacity: 0 !important;
}

.video-card:hover .video-overlay {
  opacity: 1;
}

.play-icon {
  font-size: 3rem;
  color: white;
}

.video-status {
  position: absolute;
  top: 10px;
  right: 10px;
  padding: 5px 12px;
  border-radius: 15px;
  font-size: 0.85rem;
  font-weight: bold;
  color: white;
  z-index: 2;
}

.video-status.pending {
  background-color: #ff9800;
}

.video-status.approved {
  background-color: #4caf50;
}

.video-status.rejected {
  background-color: #f44336;
}

.heat-badge {
  position: absolute;
  bottom: 8px;
  right: 8px;
  background: linear-gradient(135deg, #ff6b6b, #ffa500);
  color: white;
  padding: 3px 10px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 0.8rem;
  font-weight: bold;
  box-shadow: 0 2px 6px rgba(255, 107, 107, 0.4);
  z-index: 2;
}

.heat-icon {
  font-size: 0.9rem;
}

.progress-bar {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 4px;
  background-color: rgba(0, 0, 0, 0.3);
  z-index: 2;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(135deg, #87ceeb, #add8e6);
  transition: width 0.1s linear;
}

.video-info {
  padding: 20px;
}

.video-title {
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 10px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.video-desc {
  font-size: 0.9rem;
  color: #8b7355;
  margin: 0 0 15px 0;
}

.video-meta {
  display: flex;
  gap: 15px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #999;
  font-size: 0.9rem;
}

.meta-icon {
  font-size: 1rem;
}

.load-more {
  display: flex;
  justify-content: center;
  margin-top: 40px;
}

@media (max-width: 1200px) {
  .videos-grid {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  }
}

@media (max-width: 768px) {
  .videos-page {
    padding: 20px;
  }
  
  .page-header {
    flex-direction: column;
    gap: 20px;
    align-items: flex-start;
  }
  
  .page-title {
    font-size: 2rem;
  }
  
  .videos-grid {
    grid-template-columns: 1fr;
    gap: 20px;
  }
}
</style>
