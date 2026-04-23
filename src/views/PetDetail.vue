<template>
  <div class="pet-detail-page">
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>{{ t('common.loading') }}</p>
    </div>
    
    <template v-else>
      <div v-if="pet.id" class="pet-detail">
        <button class="btn-back" @click="goBack">← {{ t('common.back') }}</button>
        
        <div class="pet-content">
          <div class="pet-image-section">
            <div class="main-image">
              <img :src="pet.image" :alt="pet.name" class="pet-img" />
            </div>
          </div>
          
          <div class="pet-info-section">
            <div class="pet-header">
              <h1 class="pet-name">{{ pet.name }}</h1>
              <div class="pet-owner">
                <span class="owner-label">{{ t('pet.ownerLabel') }}</span>
                <span class="owner-name">{{ pet.username }}</span>
              </div>
            </div>
            
            <div class="pet-stats">
              <div class="stat-item">
                <span class="stat-icon">🔥</span>
                <span class="stat-value">{{ pet.heat_score || 0 }} 热度</span>
              </div>
              <div class="stat-item">
                <span class="stat-icon">👁️</span>
                <span class="stat-value">{{ pet.views || 0 }}</span>
              </div>
              <div class="stat-item" @click="handleLike">
                <span class="stat-icon">{{ isLiked ? '❤️' : '🤍' }}</span>
                <span class="stat-value">{{ pet.likes }}</span>
              </div>
              <div class="stat-item">
                <span class="stat-icon">💬</span>
                <span class="stat-value">{{ pet.comments }}</span>
              </div>
            </div>
            
            <div class="pet-description" v-if="pet.description">
              <h3 class="section-title">{{ t('pet.description') }}</h3>
              <p class="description-text">{{ pet.description }}</p>
            </div>
            
            <div class="pet-actions" v-if="!userStore.isLoggedIn">
              <p class="login-hint">{{ t('pet.loginHint') }}</p>
              <button class="btn-login" @click="goLogin">{{ t('pet.goLogin') }}</button>
            </div>
          </div>
        </div>
        
        <div class="comments-section">
          <h3 class="section-title">{{ t('pet.comments') }} ({{ comments.length }})</h3>
          
          <div class="comment-input-section" v-if="userStore.isLoggedIn">
            <textarea 
              v-model="newComment" 
              :placeholder="t('pet.commentPlaceholder')" 
              class="comment-input"
              rows="3"
              @keyup.enter.prevent="handleAddComment"
            ></textarea>
            <div class="comment-actions">
              <button class="btn-comment" @click="handleAddComment" :disabled="!newComment.trim()">
                {{ t('pet.submitComment') }}
              </button>
            </div>
          </div>
          
          <div v-if="commentsLoading" class="comments-loading">
            <p>{{ t('pet.loadingComments') }}</p>
          </div>
          
          <div v-else class="comments-list">
            <div 
              v-for="comment in comments" 
              :key="comment.id" 
              class="comment-item"
            >
              <div class="comment-avatar">
                <span class="avatar-placeholder">🐾</span>
              </div>
              <div class="comment-content">
                <div class="comment-header">
                  <span class="comment-user">{{ comment.user_name || t('pet.unknownUser') }}</span>
                  <span class="comment-time">{{ formatDate(comment.created_at) }}</span>
                </div>
                <p class="comment-text">{{ comment.content }}</p>
              </div>
            </div>
            
            <div v-if="comments.length === 0" class="no-comments">
              <p>{{ t('pet.noComments') }}</p>
            </div>
          </div>
        </div>
      </div>
      
      <div v-else class="not-found">
        <div class="not-found-icon">😿</div>
        <p class="not-found-text">{{ t('pet.petNotFound') }}</p>
        <button class="btn-go-back" @click="goBack">{{ t('pet.backToHome') }}</button>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { getPetById, likePet, unlikePet, getPetComments, addComment } from '@/api/pet'
import { getImageUrl, formatDate } from '@/utils'

const route = useRoute()
const router = useRouter()
const { t } = useI18n()
const userStore = useUserStore()

const petId = computed(() => parseInt(route.params.id as string) || 0)
const pet = ref<any>({})
const comments = ref<any[]>([])
const loading = ref(false)
const commentsLoading = ref(false)
const isLiked = ref(false)
const newComment = ref('')

const fetchPet = async () => {
  if (!petId.value) return
  
  loading.value = true
  try {
    const data = await getPetById(petId.value)
    pet.value = {
      id: data.id,
      name: data.name,
      username: data.owner?.nickname || data.owner?.username || t('pet.unknownUser'),
      image: getImageUrl(data.image_url),
      description: data.description,
      likes: data.likes_count || 0,
      views: data.views_count || 0,
      heat_score: data.heat_score || 0,
      comments: data.comments_count || 0,
      is_liked: !!data.is_liked
    }
    isLiked.value = !!data.is_liked
    fetchComments()
  } catch (error) {
    console.error('Failed to fetch pet:', error)
    pet.value = {}
  } finally {
    loading.value = false
  }
}

const fetchComments = async () => {
  if (!petId.value) return
  
  commentsLoading.value = true
  try {
    const data = await getPetComments(petId.value, { limit: 20 })
    comments.value = (data || []).map(comment => ({
      ...comment,
      user_name: comment.user?.nickname || comment.user?.username || t('pet.unknownUser')
    }))
  } catch (error) {
    console.error('Failed to fetch comments:', error)
    comments.value = []
  } finally {
    commentsLoading.value = false
  }
}

const handleLike = async () => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  
  try {
    let result
    if (isLiked.value) {
      result = await unlikePet(petId.value)
    } else {
      result = await likePet(petId.value)
    }
    
    if (result) {
      isLiked.value = !!result.liked
      pet.value.likes = result.likes_count || 0
      pet.value.heat_score = result.heat_score || 0
      pet.value.is_liked = !!result.liked
    }
  } catch (error) {
    console.error('Failed to like/unlike:', error)
  }
}

const handleAddComment = async () => {
  if (!newComment.value.trim()) return
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  
  try {
    await addComment(petId.value, { content: newComment.value.trim() })
    newComment.value = ''
    pet.value.comments++
    fetchComments()
  } catch (error) {
    console.error('Failed to add comment:', error)
  }
}

const goBack = () => {
  router.back()
}

const goLogin = () => {
  router.push('/login')
}

onMounted(() => {
  fetchPet()
})
</script>

<style scoped>
.pet-detail-page {
  min-height: 100vh;
  padding: 20px;
  background: linear-gradient(135deg, #fffaf0 0%, #ffe4b5 100%);
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100px 20px;
  gap: 20px;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f5deb3;
  border-top-color: #87ceeb;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.not-found {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100px 20px;
  gap: 20px;
}

.not-found-icon {
  font-size: 5rem;
}

.not-found-text {
  font-size: 1.5rem;
  color: #5c3a21;
  font-weight: bold;
  margin: 0;
}

.btn-go-back {
  padding: 12px 30px;
  font-size: 1rem;
  font-weight: bold;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-go-back:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(135, 206, 235, 0.4);
}

.pet-detail {
  max-width: 1200px;
  margin: 0 auto;
}

.btn-back {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 10px 20px;
  font-size: 0.95rem;
  color: #5c3a21;
  background: white;
  border: 2px solid #f5deb3;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 20px;
}

.btn-back:hover {
  background: #fffaf0;
  border-color: #87ceeb;
}

.pet-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 40px;
  margin-bottom: 40px;
  background: white;
  border-radius: 20px;
  padding: 30px;
  border: 3px solid #f5deb3;
}

.pet-image-section {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.main-image {
  width: 100%;
  aspect-ratio: 1/1;
  border-radius: 15px;
  overflow: hidden;
  background-color: #f9f5f0;
  border: 2px solid #f5deb3;
}

.pet-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.pet-info-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.pet-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
}

.pet-name {
  font-size: 2rem;
  color: #5c3a21;
  margin: 0;
  font-weight: bold;
}

.pet-owner {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 5px;
}

.owner-label {
  font-size: 0.85rem;
  color: #8b7355;
}

.owner-name {
  font-size: 1rem;
  color: #5c3a21;
  font-weight: 600;
  padding: 5px 15px;
  background: #fffaf0;
  border-radius: 15px;
  border: 1px solid #f5deb3;
}

.pet-stats {
  display: flex;
  gap: 30px;
  padding: 15px 20px;
  background: #fffaf0;
  border-radius: 15px;
  border: 2px solid #ffe4b5;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.stat-item:hover {
  transform: scale(1.05);
}

.stat-icon {
  font-size: 1.5rem;
}

.stat-value {
  font-size: 1.1rem;
  color: #5c3a21;
  font-weight: bold;
}

.pet-description {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.section-title {
  font-size: 1.1rem;
  color: #5c3a21;
  margin: 0;
  font-weight: 600;
}

.description-text {
  font-size: 1rem;
  color: #8b7355;
  line-height: 1.8;
  margin: 0;
}

.pet-actions {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 15px;
  padding: 20px;
  background: #fffaf0;
  border-radius: 15px;
  border: 2px dashed #f5deb3;
}

.login-hint {
  font-size: 0.95rem;
  color: #8b7355;
  margin: 0;
}

.btn-login {
  padding: 10px 25px;
  font-size: 0.95rem;
  font-weight: 600;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-login:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(135, 206, 235, 0.4);
}

.comments-section {
  background: white;
  border-radius: 20px;
  padding: 30px;
  border: 3px solid #f5deb3;
}

.comments-section .section-title {
  margin-bottom: 20px;
  font-size: 1.2rem;
}

.comment-input-section {
  margin-bottom: 25px;
  padding-bottom: 25px;
  border-bottom: 1px dashed #f5deb3;
}

.comment-input {
  width: 100%;
  padding: 12px 16px;
  font-size: 1rem;
  border: 2px solid #f5deb3;
  border-radius: 12px;
  background-color: white;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
  resize: none;
  font-family: inherit;
  margin-bottom: 12px;
}

.comment-input:focus {
  border-color: #87ceeb;
  box-shadow: 0 0 0 3px rgba(135, 206, 235, 0.3);
}

.comment-actions {
  display: flex;
  justify-content: flex-end;
}

.btn-comment {
  padding: 10px 25px;
  font-size: 0.95rem;
  font-weight: bold;
  color: white;
  background: linear-gradient(135deg, #87ceeb 0%, #6bb3d9 100%);
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-comment:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(135, 206, 235, 0.4);
}

.btn-comment:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.comments-loading {
  text-align: center;
  padding: 20px;
  color: #8b7355;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.comment-item {
  display: flex;
  gap: 12px;
  padding: 15px;
  background: #fffaf0;
  border-radius: 12px;
  border: 1px solid #f5deb3;
}

.comment-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  flex-shrink: 0;
}

.comment-content {
  flex: 1;
  min-width: 0;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.comment-user {
  font-size: 0.95rem;
  color: #5c3a21;
  font-weight: 600;
}

.comment-time {
  font-size: 0.8rem;
  color: #8b7355;
}

.comment-text {
  font-size: 0.95rem;
  color: #5c3a21;
  line-height: 1.5;
  margin: 0;
}

.no-comments {
  text-align: center;
  padding: 20px;
  color: #8b7355;
}

@media (max-width: 768px) {
  .pet-content {
    grid-template-columns: 1fr;
    gap: 25px;
  }
  
  .pet-header {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .pet-owner {
    align-items: flex-start;
  }
}
</style>
