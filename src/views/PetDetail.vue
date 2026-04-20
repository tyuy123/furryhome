<template>
  <div class="pet-detail-page">
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>
    
    <div v-else class="pet-detail" v-if="pet.id">
      <button class="btn-back" @click="goBack">← 返回</button>
      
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
              <span class="owner-label">主人：</span>
              <span class="owner-name">{{ pet.username }}</span>
            </div>
          </div>
          
          <div class="pet-stats">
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
            <h3 class="section-title">描述</h3>
            <p class="description-text">{{ pet.description }}</p>
          </div>
          
          <div class="pet-actions" v-if="!userStore.isLoggedIn">
            <p class="login-hint">登录后可以点赞和评论哦~</p>
            <button class="btn-login" @click="goLogin">去登录</button>
          </div>
        </div>
      </div>
      
      <div class="comments-section">
        <h3 class="section-title">评论 ({{ comments.length }})</h3>
        
        <div class="comment-input-section" v-if="userStore.isLoggedIn">
          <textarea 
            v-model="newComment" 
            placeholder="说点什么吧..." 
            class="comment-input"
            rows="3"
            @keyup.enter.prevent="handleAddComment"
          ></textarea>
          <div class="comment-actions">
            <button class="btn-comment" @click="handleAddComment" :disabled="!newComment.trim()">
              发布评论
            </button>
          </div>
        </div>
        
        <div v-if="commentsLoading" class="comments-loading">
          <p>加载评论中...</p>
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
                <span class="comment-user">{{ comment.user_name || '匿名用户' }}</span>
                <span class="comment-time">{{ formatDate(comment.created_at) }}</span>
              </div>
              <p class="comment-text">{{ comment.content }}</p>
            </div>
          </div>
          
          <div v-if="comments.length === 0" class="no-comments">
            <p>暂无评论，快来抢沙发吧！</p>
          </div>
        </div>
      </div>
    </div>
    
    <div v-else class="not-found" v-if="!loading">
      <div class="not-found-icon">😿</div>
      <p class="not-found-text">宠物不存在</p>
      <button class="btn-go-back" @click="goBack">返回首页</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getPetById, likePet, unlikePet, getPetComments, addComment } from '@/api/pet'
import { getImageUrl, formatDate } from '@/utils'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const petId = computed(() => parseInt(route.params.id) || 0)
const pet = ref({})
const comments = ref([])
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
      username: data.owner?.nickname || data.owner?.username || '匿名用户',
      image: getImageUrl(data.image_url),
      likes: data.likes_count || 0,
      comments: data.comments_count || 0,
      description: data.description || '',
      created_at: data.created_at
    }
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
    const data = await getPetComments(petId.value)
    comments.value = data || []
  } catch (error) {
    console.error('Failed to fetch comments:', error)
    comments.value = []
  } finally {
    commentsLoading.value = false
  }
}

const goBack = () => {
  router.back()
}

const goLogin = () => {
  router.push('/login')
}

const handleLike = async () => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  
  try {
    if (isLiked.value) {
      await unlikePet(petId.value)
      isLiked.value = false
      pet.value.likes = Math.max(0, pet.value.likes - 1)
    } else {
      await likePet(petId.value)
      isLiked.value = true
      pet.value.likes += 1
    }
  } catch (error) {
    console.error('Like failed:', error)
    alert('操作失败，请重试')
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
    fetchComments()
    pet.value.comments += 1
  } catch (error) {
    console.error('Add comment failed:', error)
    alert('评论失败，请重试')
  }
}

onMounted(() => {
  fetchPet()
  fetchComments()
})
</script>

<style scoped>
.pet-detail-page {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 20px;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid rgba(135, 206, 235, 0.3);
  border-top-color: #87ceeb;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.btn-back {
  display: inline-flex;
  align-items: center;
  padding: 10px 20px;
  font-size: 0.95rem;
  color: #5c3a21;
  background: #f5deb3;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 20px;
}

.btn-back:hover {
  background: #e6d5b8;
}

.pet-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 40px;
  margin-bottom: 40px;
}

.pet-image-section {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.main-image {
  width: 100%;
  aspect-ratio: 1/1;
  border-radius: 20px;
  overflow: hidden;
  background-color: #f9f5f0;
  border: 3px solid #f5deb3;
}

.pet-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.pet-info-section {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.pet-header {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.pet-name {
  font-size: 2rem;
  color: #5c3a21;
  margin: 0;
  font-weight: bold;
}

.pet-owner {
  font-size: 0.95rem;
  color: #8b7355;
}

.owner-label {
  margin-right: 5px;
}

.owner-name {
  font-weight: 600;
}

.pet-stats {
  display: flex;
  gap: 30px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: #fffaf0;
  border-radius: 15px;
  border: 2px solid #f5deb3;
  cursor: pointer;
  transition: all 0.3s ease;
}

.stat-item:hover {
  background: #ffe4b5;
  transform: translateY(-2px);
}

.stat-icon {
  font-size: 1.3rem;
}

.stat-value {
  font-size: 1.1rem;
  font-weight: bold;
  color: #5c3a21;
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
  box-shadow: 0 5px 15px rgba(173, 216, 230, 0.4);
}

.comments-section {
  background: #fffaf0;
  border-radius: 20px;
  padding: 25px;
  border: 2px solid #f5deb3;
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
  border-radius: 10px;
  background-color: white;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
  resize: none;
  font-family: inherit;
  box-sizing: border-box;
}

.comment-input:focus {
  border-color: #87ceeb;
  box-shadow: 0 0 0 3px rgba(135, 206, 235, 0.3);
}

.comment-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 10px;
}

.btn-comment {
  padding: 10px 25px;
  font-size: 0.95rem;
  font-weight: 600;
  color: white;
  background: linear-gradient(135deg, #ff6b6b 0%, #e55555 100%);
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-comment:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(255, 107, 107, 0.4);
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
  gap: 15px;
  padding: 15px;
  background: white;
  border-radius: 12px;
}

.comment-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #f5deb3;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.avatar-placeholder {
  font-size: 1.2rem;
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
  font-weight: 600;
  color: #5c3a21;
}

.comment-time {
  font-size: 0.85rem;
  color: #a0826d;
}

.comment-text {
  font-size: 0.95rem;
  color: #8b7355;
  line-height: 1.6;
  margin: 0;
}

.no-comments {
  text-align: center;
  padding: 30px;
  color: #a0826d;
}

.not-found {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 20px;
}

.not-found-icon {
  font-size: 5rem;
}

.not-found-text {
  font-size: 1.3rem;
  color: #8b7355;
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
  box-shadow: 0 5px 15px rgba(173, 216, 230, 0.4);
}

@media (max-width: 900px) {
  .pet-content {
    grid-template-columns: 1fr;
    gap: 30px;
  }
}

@media (max-width: 600px) {
  .pet-name {
    font-size: 1.6rem;
  }
  
  .pet-stats {
    flex-wrap: wrap;
    gap: 15px;
  }
  
  .stat-item {
    flex: 1;
    justify-content: center;
  }
}
</style>
