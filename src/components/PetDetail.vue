<template>
  <div class="pet-detail-modal" @click.self="$emit('close')">
    <div class="pet-detail-content" v-loading="loading">
      <div class="pet-detail-header">
        <h2 class="pet-detail-title">宠物详情 - {{ pet.name || '加载中...' }}</h2>
        <button class="close-btn" @click="$emit('close')">✕</button>
      </div>
      
      <div class="pet-detail-body">
        <div class="pet-image-section">
          <img :src="pet.image_url" :alt="pet.name" class="pet-detail-image" />
        </div>
        
        <div class="pet-info-section">
          <div class="info-card info-card-blue">
            <div class="info-row">
              <span class="info-label">发表人：</span>
              <span class="info-value">{{ pet.owner?.nickname || pet.owner?.username || '匿名用户' }}</span>
            </div>
            <div class="info-row">
              <span class="info-label">发表时间：</span>
              <span class="info-value">{{ formatDate(pet.created_at) }}</span>
            </div>
          </div>
          
          <div class="info-card info-card-orange" @click="handleLike">
            <div class="info-row stat-row">
              <span class="stat-icon-heart">{{ isLiked ? '❤️' : '🤍' }}</span>
              <span class="info-label">收藏数量：</span>
              <span class="info-value">{{ pet.likes_count || 0 }} 颗心</span>
            </div>
            <div class="info-row stat-row">
              <span class="stat-icon-comment">💬</span>
              <span class="info-label">评论数：</span>
              <span class="info-value">{{ pet.comments_count || 0 }}</span>
            </div>
          </div>
          
          <div class="info-card info-card-beige">
            <div class="info-row">
              <span class="desc-icon">📝</span>
              <span class="info-label desc-label">宠物描述</span>
            </div>
            <p class="description-text">{{ pet.description || '暂无描述' }}</p>
          </div>
          
          <div class="decorative-elements">
            <span class="paw-print">🐾</span>
            <span class="paw-print">🐾</span>
          </div>
        </div>
      </div>
      
      <div class="comments-section">
        <h3 class="comments-title">💬 评论列表</h3>
        
        <div class="comments-list" v-if="comments.length > 0">
          <div v-for="comment in comments" :key="comment.id" class="comment-item">
            <div class="comment-avatar">
              <img :src="comment.user?.avatar || getDefaultAvatar(comment.user?.username)" :alt="comment.user?.nickname || '用户'" class="avatar-img" />
            </div>
            <div class="comment-main">
              <div class="comment-header">
                <span class="comment-author">{{ comment.user?.nickname || comment.user?.username || '匿名用户' }}</span>
                <span class="comment-date">{{ formatDate(comment.created_at) }}</span>
              </div>
              <p class="comment-content">{{ comment.content }}</p>
            </div>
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
          />
          <div class="comment-input-footer">
            <span class="paw-print-footer">🐾</span>
            <span class="paw-print-footer">🐾</span>
            <button 
              class="submit-comment-btn" 
              :disabled="!newComment.trim() || submittingComment"
              @click="handleSubmitComment"
            >
              <span class="btn-icon">💬</span>
              <span v-if="submittingComment">发送中...</span>
              <span v-else>发表评论</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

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
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hour = String(date.getHours()).padStart(2, '0')
  const minute = String(date.getMinutes()).padStart(2, '0')
  return `${year}/${month}/${day} ${hour}:${minute}`
}

const getDefaultAvatar = (username) => {
  const seed = (username || 'user').charCodeAt(0) % 3
  const animals = ['https://place-puppy.com/100x100', 'https://placekitten.com/100/100', 'https://loremflickr.com/100/100/pet']
  return animals[seed]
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
  background-color: #fffaf0;
  border-radius: 25px;
  width: 100%;
  max-width: 900px;
  max-height: 90vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.pet-detail-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 30px;
  border-bottom: 2px solid #f5deb3;
  flex-shrink: 0;
  background: linear-gradient(to bottom, #fffaf0, #fff8e6);
}

.pet-detail-title {
  font-size: 2.2rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
  font-family: 'Georgia', serif;
}

.close-btn {
  width: 40px;
  height: 40px;
  border: none;
  background-color: #f5deb3;
  border-radius: 50%;
  font-size: 1.3rem;
  color: #8b7355;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background-color: #8b7355;
  color: #fffaf0;
  transform: rotate(90deg);
}

.pet-detail-body {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 25px;
  padding: 25px 30px;
  flex-shrink: 0;
}

.pet-image-section {
  display: flex;
  align-items: center;
  justify-content: center;
}

.pet-detail-image {
  width: 100%;
  max-height: 450px;
  object-fit: cover;
  border-radius: 20px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.pet-info-section {
  display: flex;
  flex-direction: column;
  gap: 15px;
  position: relative;
}

.info-card {
  padding: 20px 25px;
  border-radius: 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.info-card-blue {
  background-color: #c9e4f0;
}

.info-card-orange {
  background: linear-gradient(135deg, #ffdab9, #ffcba4);
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.info-card-orange:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 218, 185, 0.5);
}

.info-card-beige {
  background-color: #faebd7;
}

.info-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.stat-row {
  gap: 12px;
}

.info-label {
  font-size: 1.2rem;
  font-weight: 600;
  color: #5c3a21;
}

.info-value {
  font-size: 1.3rem;
  font-weight: bold;
  color: #3d2817;
}

.stat-icon-heart {
  font-size: 1.8rem;
  cursor: pointer;
}

.stat-icon-comment {
  font-size: 1.5rem;
}

.desc-icon {
  font-size: 1.4rem;
}

.desc-label {
  font-size: 1.3rem;
}

.description-text {
  font-size: 1.15rem;
  color: #3d2817;
  line-height: 1.6;
  margin: 5px 0 0 0;
  white-space: pre-wrap;
}

.decorative-elements {
  position: absolute;
  right: 10px;
  bottom: -10px;
  display: flex;
  align-items: flex-end;
  gap: 5px;
}

.paw-print {
  font-size: 2.5rem;
  opacity: 0.4;
}

.decorative-elements::after {
  content: '💕';
  font-size: 1.5rem;
  position: absolute;
  right: -5px;
  top: -30px;
}

.decorative-elements::before {
  content: '🐾';
  font-size: 1.2rem;
  opacity: 0.3;
  position: absolute;
  right: 30px;
  top: -15px;
}

.comments-section {
  padding: 20px 30px;
  border-top: 2px solid #f5deb3;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.comments-title {
  font-size: 1.5rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
  flex-shrink: 0;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 250px;
  overflow-y: auto;
  flex-shrink: 0;
  padding-right: 10px;
}

.comments-list::-webkit-scrollbar {
  width: 8px;
}

.comments-list::-webkit-scrollbar-track {
  background: #fff8e6;
  border-radius: 4px;
}

.comments-list::-webkit-scrollbar-thumb {
  background: #d4c5b8;
  border-radius: 4px;
}

.comments-list::-webkit-scrollbar-thumb:hover {
  background: #8b7355;
}

.comment-item {
  display: flex;
  gap: 15px;
  padding: 15px 20px;
  background-color: white;
  border-radius: 18px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  border: 1px solid #f5deb3;
}

.comment-avatar {
  flex-shrink: 0;
}

.avatar-img {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid #ffdab9;
}

.comment-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.comment-author {
  font-size: 1.15rem;
  font-weight: bold;
  color: #5c3a21;
}

.comment-date {
  font-size: 0.95rem;
  color: #8b7355;
}

.comment-content {
  font-size: 1.05rem;
  color: #3d2817;
  line-height: 1.5;
  margin: 0;
  word-break: break-word;
}

.no-comments {
  text-align: center;
  padding: 30px;
  color: #8b7355;
  font-size: 1rem;
  background-color: #fffaf0;
  border-radius: 18px;
  border: 2px dashed #f5deb3;
}

.comment-input-section {
  display: flex;
  flex-direction: column;
  gap: 15px;
  flex-shrink: 0;
}

.comment-textarea {
  width: 100%;
  padding: 18px 20px;
  border: 2px solid #d4c5b8;
  border-radius: 18px;
  font-size: 1.1rem;
  color: #5c3a21;
  background-color: white;
  outline: none;
  resize: none;
  transition: border-color 0.3s ease, box-shadow 0.3s ease;
  font-family: inherit;
}

.comment-textarea:focus {
  border-color: #ffdab9;
  box-shadow: 0 0 0 3px rgba(255, 218, 185, 0.3);
}

.comment-textarea::placeholder {
  color: #a0826d;
  font-size: 1.1rem;
}

.comment-input-footer {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}

.paw-print-footer {
  font-size: 2rem;
  opacity: 0.3;
}

.submit-comment-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 30px;
  background: linear-gradient(135deg, #ffdab9, #ffcba4);
  color: #5c3a21;
  border: none;
  border-radius: 25px;
  font-size: 1.1rem;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
}

.submit-comment-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #ffcba4, #ffdab9);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 218, 185, 0.5);
}

.submit-comment-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-icon {
  font-size: 1.2rem;
}

@media (max-width: 768px) {
  .pet-detail-modal {
    padding: 10px;
  }
  
  .pet-detail-content {
    max-height: 95vh;
    border-radius: 20px;
  }
  
  .pet-detail-header {
    padding: 15px 20px;
  }
  
  .pet-detail-title {
    font-size: 1.5rem;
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
    max-height: 200px;
  }
  
  .comment-item {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .comment-avatar {
    width: 50px;
    height: 50px;
  }
  
  .comment-input-footer {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
  }
  
  .paw-print-footer {
    display: none;
  }
  
  .submit-comment-btn {
    width: 100%;
    justify-content: center;
  }
}
</style>
