<template>
  <div class="my-videos-page">
    <div class="page-header">
      <button class="btn btn-back" @click="goBack">← {{ t('common.back') }}</button>
      <h1 class="page-title">{{ t('video.myVideos') }}</h1>
      <button class="btn btn-primary upload-btn" @click="goUpload">
        <span>📤</span> {{ t('video.uploadNew') }}
      </button>
    </div>
    
    <div class="filter-section">
      <div class="filter-tabs">
        <button 
          v-for="tab in filterTabs" 
          :key="tab.value"
          class="filter-tab" 
          :class="{ active: currentFilter === tab.value }"
          @click="currentFilter = tab.value"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>
    
    <div class="videos-content">
      <div v-if="loading" class="loading-container">
        <div class="loading-spinner"></div>
        <span>{{ t('common.loading') }}</span>
      </div>
      
      <div v-else-if="filteredVideos.length === 0" class="empty-container">
        <div class="empty-icon">🎬</div>
        <p class="empty-text">{{ getEmptyText() }}</p>
        <button v-if="currentFilter === ''" class="btn btn-primary" @click="goUpload">
          {{ t('video.uploadNew') }}
        </button>
      </div>
      
      <div v-else class="videos-list">
        <div 
          v-for="video in filteredVideos" 
          :key="video.id" 
          class="video-item"
        >
          <div class="video-thumbnail" @click="goDetail(video.id)">
            <img 
              :src="getThumbnail(video)" 
              :alt="video.title" 
              class="thumbnail-img"
            />
            <div class="video-status" :class="video.status">
              {{ getStatusText(video.status) }}
            </div>
            <div class="video-duration" v-if="video.duration > 0">
              {{ formatDuration(video.duration) }}
            </div>
          </div>
          
          <div class="video-info">
            <div class="info-header">
              <h3 class="video-title" @click="goDetail(video.id)">{{ video.title }}</h3>
              <div class="status-badge" :class="video.status">
                {{ getStatusText(video.status) }}
              </div>
            </div>
            
            <p v-if="video.description" class="video-desc">{{ truncateText(video.description, 80) }}</p>
            
            <div class="info-footer">
              <div class="video-stats">
                <span class="stat-item">👁️ {{ video.views_count }}</span>
                <span class="stat-item">❤️ {{ video.likes_count }}</span>
              </div>
              
              <div class="video-date">
                {{ formatDate(video.created_at) }}
              </div>
              
              <div class="video-actions">
                <button 
                  class="action-btn delete-btn" 
                  @click="handleDelete(video)"
                >
                  🗑️ {{ t('common.delete') }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <Teleport to="body">
      <div v-if="showDeleteModal" class="delete-modal">
        <div class="modal-content">
          <h3 class="modal-title">{{ t('common.delete') }}</h3>
          <p class="modal-message">{{ t('video.deleteConfirm') }}</p>
          <div class="modal-actions">
            <button class="btn btn-cancel" @click="showDeleteModal = false">
              {{ t('common.cancel') }}
            </button>
            <button class="btn btn-danger" @click="confirmDelete">
              {{ t('common.delete') }}
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { getMyVideos, deleteVideo } from '@/api/video'
import type { Video } from '@/types'
import { getImageUrl } from '@/utils'

const router = useRouter()
const { t } = useI18n()

const videos = ref<Video[]>([])
const loading = ref(true)
const currentFilter = ref('')
const showDeleteModal = ref(false)
const videoToDelete = ref<Video | null>(null)

const filterTabs = computed(() => [
  { value: '', label: t('common.all') },
  { value: 'pending', label: t('video.reviewPending') },
  { value: 'approved', label: t('video.reviewApproved') },
  { value: 'rejected', label: t('video.reviewRejected') }
])

const filteredVideos = computed(() => {
  if (currentFilter.value === '') {
    return videos.value
  }
  return videos.value.filter(v => v.status === currentFilter.value)
})

const goBack = () => {
  router.back()
}

const goUpload = () => {
  router.push('/video-upload')
}

const goDetail = (videoId: number) => {
  router.push(`/videos/${videoId}`)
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

const formatDate = (dateStr?: string) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString()
}

const formatDuration = (seconds: number) => {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

const getEmptyText = () => {
  if (currentFilter.value === 'pending') {
    return '暂无待审核的视频'
  }
  if (currentFilter.value === 'approved') {
    return '暂无已通过的视频'
  }
  if (currentFilter.value === 'rejected') {
    return '暂无已拒绝的视频'
  }
  return t('video.noVideo')
}

const handleDelete = (video: Video) => {
  videoToDelete.value = video
  showDeleteModal.value = true
}

const confirmDelete = async () => {
  if (!videoToDelete.value) return
  
  try {
    await deleteVideo(videoToDelete.value.id)
    alert('删除成功')
    videos.value = videos.value.filter(v => v.id !== videoToDelete.value!.id)
  } catch (error) {
    console.error('Delete failed:', error)
    alert('删除失败')
  } finally {
    showDeleteModal.value = false
    videoToDelete.value = null
  }
}

const fetchMyVideos = async () => {
  loading.value = true
  
  try {
    const data = await getMyVideos({ limit: 100 })
    videos.value = (data as unknown as Video[]) || []
  } catch (error) {
    console.error('Failed to fetch videos:', error)
    videos.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchMyVideos()
})
</script>

<style scoped>
.my-videos-page {
  padding: 40px;
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.page-title {
  font-size: 2rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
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

.btn-primary {
  background-color: #add8e6;
  color: #5c3a21;
}

.btn-primary:hover {
  background-color: #87ceeb;
}

.btn-danger {
  background-color: #ff6b6b;
  color: white;
}

.btn-danger:hover {
  background-color: #ee5a5a;
}

.btn-cancel {
  background-color: #f0f0f0;
  color: #666;
}

.btn-cancel:hover {
  background-color: #e0e0e0;
}

.upload-btn {
  display: flex;
  align-items: center;
  gap: 8px;
}

.filter-section {
  margin-bottom: 30px;
}

.filter-tabs {
  display: flex;
  gap: 10px;
}

.filter-tab {
  padding: 10px 25px;
  font-size: 0.95rem;
  font-weight: 500;
  border: none;
  border-radius: 20px;
  background-color: #f5f5f5;
  color: #666;
  cursor: pointer;
  transition: all 0.3s ease;
}

.filter-tab:hover {
  background-color: #e8e8e8;
}

.filter-tab.active {
  background-color: #add8e6;
  color: #5c3a21;
  font-weight: bold;
}

.loading-container,
.empty-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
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
  font-size: 4rem;
  margin-bottom: 20px;
}

.empty-text {
  font-size: 1.1rem;
  margin-bottom: 20px;
}

.videos-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.video-item {
  display: flex;
  background-color: white;
  border-radius: 15px;
  overflow: hidden;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.video-item:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.video-thumbnail {
  position: relative;
  width: 220px;
  min-width: 220px;
  cursor: pointer;
  padding-top: 56.25%;
  background-color: #1a1a2e;
}

.thumbnail-img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.video-status {
  position: absolute;
  top: 10px;
  left: 10px;
  padding: 5px 12px;
  border-radius: 15px;
  font-size: 0.75rem;
  font-weight: bold;
  color: white;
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

.video-duration {
  position: absolute;
  bottom: 10px;
  right: 10px;
  background-color: rgba(0, 0, 0, 0.7);
  color: white;
  padding: 3px 8px;
  border-radius: 4px;
  font-size: 0.75rem;
}

.video-info {
  flex: 1;
  padding: 20px;
  display: flex;
  flex-direction: column;
}

.info-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 10px;
}

.video-title {
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
  cursor: pointer;
}

.video-title:hover {
  color: #87ceeb;
}

.status-badge {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: bold;
  color: white;
}

.status-badge.pending {
  background-color: #ff9800;
}

.status-badge.approved {
  background-color: #4caf50;
}

.status-badge.rejected {
  background-color: #f44336;
}

.video-desc {
  font-size: 0.9rem;
  color: #8b7355;
  margin: 0 0 15px 0;
}

.info-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: auto;
}

.video-stats {
  display: flex;
  gap: 15px;
}

.stat-item {
  font-size: 0.9rem;
  color: #999;
}

.video-date {
  font-size: 0.85rem;
  color: #bbb;
}

.video-actions {
  display: flex;
  gap: 10px;
}

.action-btn {
  padding: 6px 15px;
  font-size: 0.85rem;
  border: none;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.delete-btn {
  background-color: #ffebee;
  color: #f44336;
}

.delete-btn:hover {
  background-color: #ffcdd2;
}

.delete-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1000;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-content {
  background-color: white;
  border-radius: 20px;
  padding: 30px;
  width: 100%;
  max-width: 400px;
}

.modal-title {
  font-size: 1.3rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 15px 0;
}

.modal-message {
  color: #666;
  margin: 0 0 25px 0;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
}

@media (max-width: 768px) {
  .my-videos-page {
    padding: 20px;
  }
  
  .page-header {
    flex-wrap: wrap;
    gap: 15px;
  }
  
  .page-title {
    font-size: 1.5rem;
  }
  
  .filter-tabs {
    flex-wrap: wrap;
  }
  
  .video-item {
    flex-direction: column;
  }
  
  .video-thumbnail {
    width: 100%;
    min-width: auto;
    padding-top: 56.25%;
    position: relative;
    background-color: #1a1a2e;
  }
  
  .thumbnail-img {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    object-fit: contain;
  }
}
</style>
