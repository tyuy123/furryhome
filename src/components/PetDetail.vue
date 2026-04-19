<template>
  <div class="pet-detail-modal" @click.self="$emit('close')">
    <div class="pet-detail-content" v-loading="loading">
      <div class="pet-detail-header">
        <h2 class="pet-detail-title">{{ pet.name || '宠物详情' }}</h2>
        <button class="close-btn" @click="$emit('close')">✕</button>
      </div>
      
      <div class="pet-detail-body">
        <div class="pet-image-section">
          <img :src="pet.image_url" :alt="pet.name" class="pet-detail-image" />
        </div>
        
        <div class="pet-info-section">
          <div class="pet-author">
            <span class="author-label">发帖人：</span>
            <span class="author-name">{{ pet.owner?.nickname || pet.owner?.username || '匿名用户' }}</span>
          </div>
          
          <div class="pet-date">
            <span class="date-label">发帖时间：</span>
            <span class="date-value">{{ formatDate(pet.created_at) }}</span>
          </div>
          
          <div class="pet-stats">
            <div class="stat-item" @click="handleLike">
              <span class="stat-icon">{{ isLiked ? '❤️' : '🤍' }}</span>
              <span class="stat-value">{{ pet.likes_count || 0 }}</span>
              <span class="stat-label">点赞</span>
            </div>
            <div class="stat-item">
              <span class="stat-icon">💬</span>
              <span class="stat-value">{{ pet.comments_count || 0 }}</span>
              <span class="stat-label">评论</span>
            </div>
          </div>
          
          <div class="pet-description" v-if="pet.description">
            <h3 class="description-title">📝 宠物描述</h3>
            <p class="description-text">{{ pet.description }}</p>
          </div>
        </div>
      </div>
      
      <div class="comments-section">
        <h3 class="comments-title">💬 评论列表</h3>
        
        <div class="comments-list" v-if="comments.length > 0">
          <div v-for="comment in comments" :key="comment.id" class="comment-item">
            <div class="comment-header">
              <span class="comment-author">{{ comment.user?.nickname || comment.user?.username || '匿名用户' }}</span>
              <span class="comment-date">{{ formatDate(comment.created_at) }}</span>
            </div>
            <p class="comment-content">{{ comment.content }}</p>
          </div>
        </div>
        
        <div class="no-comments" v-else>
          <span>暂无评论，快来发表第一条评论吧！</span>
        </div>
        
        <div class="comment-input-section">
          <textarea 
            v-model="newComment"
            class="comment-textarea"
            placeholder="说点什么..."
            rows="3"
            @keydown.enter.exact="handleSubmitComment"
          />
          <button 
            class="submit-comment-btn" 
            :disabled="!newComment.trim() || submittingComment"
            @click="handleSubmitComment"
          >
            <span v-if="submittingComment">发送中...</span>
            <span v-else>💬 发表评论</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'

const props = defineProps({
  petId: {
    type: Number,
    required: true
  },
  isLoggedIn: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close', 'openLogin'])

const loading = ref(false)
const submittingComment = ref(false)
const pet = ref({})
const comments = ref([])
const newComment = ref('')
const isLiked = ref(false)

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getAuthHeaders = () => {
  const token = localStorage.getItem('token')
  const headers = { 'Content-Type': 'application/json' }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }
  return headers
}

const fetchPetDetail = async () => {
  if (!props.petId) return
  
  loading.value = true
  try {
    const response = await fetch(`/api/pets/${props.petId}`)
    if (response.ok) {
      pet.value = await response.json()
    }
  } catch (error) {
    console.error('Failed to fetch pet detail:', error)
  } finally {
    loading.value = false
  }
}

const fetchComments = async () => {
  if (!props.petId) return
  
  try {
    const response = await fetch(`/api/pets/${props.petId}/comments?limit=50`)
    if (response.ok) {
      comments.value = await response.json()
    }
  } catch (error) {
    console.error('Failed to fetch comments:', error)
  }
}

const handleLike = async () => {
  if (!props.isLoggedIn) {
    emit('openLogin')
    return
  }
  
  try {
    const token = localStorage.getItem('token')
    const response = await fetch(`/api/pets/${props.petId}/like`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (response.ok) {
      const data = await response.json()
      isLiked.value = data.liked
      pet.value.likes_count = data.likes_count
    }
  } catch (error) {
    console.error('Failed to like pet:', error)
  }
}

const handleSubmitComment = async () => {
  if (!newComment.value.trim()) return
  
  if (!props.isLoggedIn) {
    emit('openLogin')
    return
  }
  
  submittingComment.value = true
  
  try {
    const token = localStorage.getItem('token')
    const response = await fetch(`/api/pets/${props.petId}/comments`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        content: newComment.value.trim()
      })
    })
    
    if (response.ok) {
      const newCommentData = await response.json()
      comments.value.unshift(newCommentData)
      pet.value.comments_count = (pet.value.comments_count || 0) + 1
      newComment.value = ''
    } else {
      const errorData = await response.json().catch(() => ({}))
      alert(errorData.detail || '评论失败')
    }
  } catch (error) {
    console.error('Failed to submit comment:', error)
    alert('评论失败，请重试')
  } finally {
    submittingComment.value = false
  }
}

watch(() => props.petId, (newId) => {
  if (newId) {
    fetchPetDetail()
    fetchComments()
    isLiked.value = false
    newComment.value = ''
  }
}, { immediate: true })
</script>

<style scoped>
.pet-detail-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1000;
  background-color: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  overflow-y: auto;
  backdrop-filter: blur(4px);
}

.pet-detail-content {
  background-color: white;
  border-radius: 20px;
  width: 100%;
  max-width: 800px;
  max-height: 90vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.pet-detail-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 30px;
  border-bottom: 1px solid #f0f0f0;
  flex-shrink: 0;
}

.pet-detail-title {
  font-size: 1.5rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
}

.close-btn {
  width: 36px;
  height: 36px;
  border: none;
  background-color: #f5f5f5;
  border-radius: 50%;
  font-size: 1.2rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background-color: #e0e0e0;
  transform: rotate(90deg);
}

.pet-detail-body {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  padding: 20px 30px;
  flex-shrink: 0;
}

.pet-image-section {
  display: flex;
  align-items: center;
  justify-content: center;
}

.pet-detail-image {
  width: 100%;
  max-height: 400px;
  object-fit: cover;
  border-radius: 15px;
}

.pet-info-section {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.pet-author,
.pet-date {
  display: flex;
  align-items: center;
  gap: 8px;
}

.author-label,
.date-label {
  font-size: 0.9rem;
  color: #8b7355;
  font-weight: 500;
}

.author-name,
.date-value {
  font-size: 1rem;
  color: #5c3a21;
  font-weight: bold;
}

.pet-stats {
  display: flex;
  gap: 20px;
  padding: 15px;
  background-color: #fffaf0;
  border-radius: 15px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  cursor: pointer;
  padding: 10px 15px;
  border-radius: 10px;
  transition: background-color 0.3s ease;
}

.stat-item:hover {
  background-color: #f5deb3;
}

.stat-icon {
  font-size: 1.5rem;
}

.stat-value {
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
}

.stat-label {
  font-size: 0.8rem;
  color: #8b7355;
}

.pet-description {
  padding: 15px;
  background-color: #f0f8ff;
  border-radius: 15px;
}

.description-title {
  font-size: 1rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 10px 0;
}

.description-text {
  font-size: 0.95rem;
  color: #5c3a21;
  line-height: 1.6;
  margin: 0;
}

.comments-section {
  padding: 20px 30px;
  border-top: 1px solid #f0f0f0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.comments-title {
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
  flex-shrink: 0;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-height: 200px;
  overflow-y: auto;
  flex-shrink: 0;
}

.comment-item {
  padding: 12px 15px;
  background-color: #fffaf0;
  border-radius: 12px;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.comment-author {
  font-size: 0.9rem;
  font-weight: bold;
  color: #5c3a21;
}

.comment-date {
  font-size: 0.8rem;
  color: #999;
}

.comment-content {
  font-size: 0.95rem;
  color: #5c3a21;
  line-height: 1.5;
  margin: 0;
  word-break: break-word;
}

.no-comments {
  text-align: center;
  padding: 20px;
  color: #999;
  font-size: 0.95rem;
}

.comment-input-section {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex-shrink: 0;
}

.comment-textarea {
  width: 100%;
  padding: 12px 15px;
  border: 1px solid #d4c5b8;
  border-radius: 12px;
  font-size: 0.95rem;
  outline: none;
  resize: none;
  transition: border-color 0.3s ease;
  font-family: inherit;
}

.comment-textarea:focus {
  border-color: #87ceeb;
}

.comment-textarea::placeholder {
  color: #999;
}

.submit-comment-btn {
  align-self: flex-end;
  padding: 10px 25px;
  background-color: #add8e6;
  color: #5c3a21;
  border: none;
  border-radius: 20px;
  font-size: 0.95rem;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
}

.submit-comment-btn:hover:not(:disabled) {
  background-color: #87ceeb;
  transform: translateY(-1px);
}

.submit-comment-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .pet-detail-modal {
    padding: 10px;
  }
  
  .pet-detail-content {
    max-height: 95vh;
  }
  
  .pet-detail-header {
    padding: 15px 20px;
  }
  
  .pet-detail-title {
    font-size: 1.3rem;
  }
  
  .pet-detail-body {
    grid-template-columns: 1fr;
    padding: 15px 20px;
  }
  
  .pet-detail-image {
    max-height: 300px;
  }
  
  .comments-section {
    padding: 15px 20px;
  }
  
  .comments-list {
    max-height: 150px;
  }
}
</style>
