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
              <div class="pet-owner-section" v-if="pet.owner_id">
                <div class="pet-owner" @click="goUserProfile(pet.owner_id)">
                  <div class="owner-avatar" v-if="pet.owner_avatar">
                    <img :src="getAvatarUrl(pet.owner_avatar)" :alt="pet.username" class="avatar-img" />
                  </div>
                  <div class="owner-avatar-placeholder" v-else>
                    <span class="avatar-text">{{ pet.username?.charAt(0)?.toUpperCase() || 'U' }}</span>
                  </div>
                  <div class="owner-info">
                    <span class="owner-label">{{ t('pet.ownerLabel') }}</span>
                    <span class="owner-name">{{ pet.username }}</span>
                  </div>
                </div>
                <button 
                  class="btn-follow"
                  :class="{ 'btn-following': isOwnerFollowed }"
                  @click.stop="toggleOwnerFollow"
                  :disabled="followingLoading || isOwnPet"
                  v-if="userStore.isLoggedIn"
                >
                  <span v-if="followingLoading">...</span>
                  <span v-else-if="isOwnPet">自己</span>
                  <span v-else-if="isOwnerFollowed">已关注</span>
                  <span v-else>+ 关注</span>
                </button>
              </div>
              <button class="btn-share" @click="openShareModal">
                <span class="share-icon">🔗</span>
                <span class="share-text">{{ t('common.share') }}</span>
              </button>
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
          <h3 class="section-title">{{ t('pet.comments') }} ({{ totalComments }})</h3>
          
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
            <template v-for="comment in comments" :key="comment.id">
              <div class="comment-item">
                <div class="comment-avatar" @click.stop="goUserProfile(comment.user?.id)">
                  <img 
                    :src="getAvatarUrl(comment.user?.avatar_url)" 
                    :alt="getUsername(comment.user)" 
                    class="avatar-img"
                    v-if="comment.user?.avatar_url"
                  />
                  <div class="avatar-placeholder" v-else>
                    <span class="avatar-text">{{ getUsername(comment.user)[0].toUpperCase() }}</span>
                  </div>
                </div>
                <div class="comment-content">
                  <div class="comment-header">
                    <span class="comment-user" @click.stop="goUserProfile(comment.user?.id)">{{ getUsername(comment.user) }}</span>
                    <span class="comment-time">{{ formatDate(comment.created_at) }}</span>
                  </div>
                  <p class="comment-text">{{ comment.content }}</p>
                  <div class="comment-footer" v-if="userStore.isLoggedIn">
                    <button 
                      class="btn-like" 
                      :class="{ 'btn-liked': comment.is_liked }"
                      @click="handleLikeComment(comment)"
                    >
                      <span class="like-icon">{{ comment.is_liked ? '❤️' : '🤍' }}</span>
                      <span class="like-count">{{ comment.likes_count || 0 }}</span>
                    </button>
                    <button 
                      class="btn-dislike" 
                      :class="{ 'btn-disliked': comment.is_disliked }"
                      @click="handleDislikeComment(comment)"
                    >
                      <span class="dislike-icon">{{ comment.is_disliked ? '💔' : '🤍' }}</span>
                      <span class="dislike-count">{{ comment.dislikes_count || 0 }}</span>
                    </button>
                    <button 
                      class="btn-reply" 
                      @click="toggleReply(comment)"
                      :class="{ 'btn-replying': replyingTo?.id === comment.id }"
                    >
                      回复
                    </button>
                    <button 
                      v-if="canDeleteComment(comment)"
                      class="btn-delete" 
                      @click="handleDeleteComment(comment)"
                    >
                      删除
                    </button>
                  </div>
                  
                  <div v-if="replyingTo?.id === comment.id" class="reply-input-section">
                    <div class="reply-hint">
                      回复
                      <span class="reply-target">{{ getUsername(comment.user) }}</span>
                      <button class="btn-cancel-reply" @click="cancelReply">取消</button>
                    </div>
                    <textarea 
                      v-model="replyContent" 
                      :placeholder="`回复 ${getUsername(comment.user)}...`" 
                      class="reply-input"
                      rows="2"
                      @keyup.enter.prevent="handleSubmitReply"
                    ></textarea>
                    <div class="reply-actions">
                      <button class="btn-submit-reply" @click="handleSubmitReply" :disabled="!replyContent.trim()">
                        发送
                      </button>
                    </div>
                  </div>
                </div>
              </div>
              
              <div v-if="comment.replies && comment.replies.length > 0" class="replies-section">
                <div 
                  v-for="(reply, index) in visibleReplies(comment)" 
                  :key="reply.id" 
                  class="reply-item"
                >
                  <div class="comment-avatar" @click.stop="goUserProfile(reply.user?.id)">
                    <img 
                      :src="getAvatarUrl(reply.user?.avatar_url)" 
                      :alt="getUsername(reply.user)" 
                      class="avatar-img"
                      v-if="reply.user?.avatar_url"
                    />
                    <div class="avatar-placeholder" v-else>
                      <span class="avatar-text">{{ getUsername(reply.user)[0].toUpperCase() }}</span>
                    </div>
                  </div>
                  <div class="comment-content">
                    <div class="comment-header">
                      <span class="comment-user" @click.stop="goUserProfile(reply.user?.id)">{{ getUsername(reply.user) }}</span>
                      <span v-if="reply.reply_to_user" class="reply-indicator">
                        回复
                        <span class="reply-target-user" @click.stop="goUserProfile(reply.reply_to_user?.id)">{{ getUsername(reply.reply_to_user) }}</span>
                      </span>
                      <span class="comment-time">{{ formatDate(reply.created_at) }}</span>
                    </div>
                    <p class="comment-text">{{ reply.content }}</p>
                    <div class="comment-footer" v-if="userStore.isLoggedIn">
                      <button 
                        class="btn-like" 
                        :class="{ 'btn-liked': reply.is_liked }"
                        @click="handleLikeComment(reply)"
                      >
                        <span class="like-icon">{{ reply.is_liked ? '❤️' : '🤍' }}</span>
                        <span class="like-count">{{ reply.likes_count || 0 }}</span>
                      </button>
                      <button 
                        class="btn-dislike" 
                        :class="{ 'btn-disliked': reply.is_disliked }"
                        @click="handleDislikeComment(reply)"
                      >
                        <span class="dislike-icon">{{ reply.is_disliked ? '💔' : '🤍' }}</span>
                        <span class="dislike-count">{{ reply.dislikes_count || 0 }}</span>
                      </button>
                      <button 
                        class="btn-reply" 
                        @click="toggleReplyToReply(comment, reply)"
                      >
                        回复
                      </button>
                      <button 
                        v-if="canDeleteComment(reply)"
                        class="btn-delete" 
                        @click="handleDeleteComment(reply)"
                      >
                        删除
                      </button>
                    </div>
                  </div>
                </div>
                
                <div class="reply-expand-section" v-if="shouldShowExpand(comment)">
                  <button 
                    v-if="!isExpanded(comment)" 
                    class="btn-expand-replies" 
                    @click="expandReplies(comment)"
                  >
                    查看更多回复 ({{ comment.replies!.length - visibleReplyCount(comment) }})
                  </button>
                  <button 
                    v-else 
                    class="btn-collapse-replies" 
                    @click="collapseReplies(comment)"
                  >
                    收起回复
                  </button>
                </div>
              </div>
            </template>
            
            <div v-if="comments.length === 0 && !commentsLoading" class="no-comments">
              <p>{{ t('pet.noComments') }}</p>
            </div>
          </div>
          
          <div class="pagination-section" v-if="totalPages > 1">
            <button 
              class="btn-page" 
              @click="prevPage" 
              :disabled="currentPage === 1"
            >
              上一页
            </button>
            <div class="page-info">
              <span class="page-current">{{ currentPage }}</span>
              <span class="page-separator">/</span>
              <span class="page-total">{{ totalPages }}</span>
            </div>
            <button 
              class="btn-page" 
              @click="nextPage" 
              :disabled="currentPage >= totalPages"
            >
              下一页
            </button>
          </div>
        </div>
      </div>
      
      <div v-else class="not-found">
        <div class="not-found-icon">😿</div>
        <p class="not-found-text">{{ t('pet.petNotFound') }}</p>
        <button class="btn-go-back" @click="goBack">{{ t('pet.backToHome') }}</button>
      </div>
    </template>
    
    <ShareModal
      v-model:is-open="showShareModal"
      :title="shareTitle"
      :description="shareDescription"
      :image-url="shareImageUrl"
      :share-url="shareUrl"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { getPetById, likePet, unlikePet, getPetComments, addComment, deletePetComment, likePetComment, dislikePetComment } from '@/api/pet'
import { followUser, unfollowUser, getFollowStatus } from '@/api/auth'
import { getImageUrl, formatDate } from '@/utils'
import type { PetComment, UserPublic } from '@/types'
import ShareModal from '@/components/ShareModal.vue'

const route = useRoute()
const router = useRouter()
const { t } = useI18n()
const userStore = useUserStore()

const PAGE_SIZE = 10
const DEFAULT_VISIBLE_REPLIES = 1
const EXPAND_INCREMENT = 5

const petId = computed(() => parseInt(route.params.id as string) || 0)
const pet = ref<any>({})
const comments = ref<PetComment[]>([])
const loading = ref(false)
const commentsLoading = ref(false)
const isLiked = ref(false)
const newComment = ref('')
const totalComments = ref(0)
const currentPage = ref(1)

const replyingTo = ref<PetComment | null>(null)
const replyingParentId = ref<number | null>(null)
const replyingToUserId = ref<number | null>(null)
const replyContent = ref('')

const expandedComments = ref<Set<number>>(new Set())
const visibleReplyCounts = ref<Map<number, number>>(new Map())

const showShareModal = ref(false)
const isOwnerFollowed = ref(false)
const followingLoading = ref(false)

const isOwnPet = computed(() => {
  return userStore.isLoggedIn && userStore.userId === pet.value.owner_id
})

const totalPages = computed(() => {
  return Math.ceil(totalComments.value / PAGE_SIZE)
})

const shareTitle = computed(() => {
  return pet.value.name || '宠物详情'
})

const shareDescription = computed(() => {
  return pet.value.description || ''
})

const shareImageUrl = computed(() => {
  return pet.value.image || ''
})

const shareUrl = computed(() => {
  return window.location.href
})

const getUsername = (user?: UserPublic) => {
  if (!user) return '未知用户'
  return user.nickname || user.username || '未知用户'
}

const getAvatarUrl = (url?: string) => {
  if (!url) return ''
  return getImageUrl(url)
}

const visibleReplies = (comment: PetComment) => {
  if (!comment.replies || comment.replies.length === 0) return []
  
  const visibleCount = visibleReplyCounts.value.get(comment.id) ?? DEFAULT_VISIBLE_REPLIES
  return comment.replies.slice(0, visibleCount)
}

const visibleReplyCount = (comment: PetComment) => {
  return visibleReplyCounts.value.get(comment.id) ?? DEFAULT_VISIBLE_REPLIES
}

const shouldShowExpand = (comment: PetComment) => {
  if (!comment.replies || comment.replies.length === 0) return false
  return comment.replies.length > DEFAULT_VISIBLE_REPLIES
}

const isExpanded = (comment: PetComment) => {
  return expandedComments.value.has(comment.id)
}

const expandReplies = (comment: PetComment) => {
  if (!comment.replies) return
  
  const currentVisible = visibleReplyCounts.value.get(comment.id) ?? DEFAULT_VISIBLE_REPLIES
  const newVisible = Math.min(currentVisible + EXPAND_INCREMENT, comment.replies.length)
  
  visibleReplyCounts.value.set(comment.id, newVisible)
  
  if (newVisible >= comment.replies.length) {
    expandedComments.value.add(comment.id)
  }
}

const collapseReplies = (comment: PetComment) => {
  expandedComments.value.delete(comment.id)
  visibleReplyCounts.value.set(comment.id, DEFAULT_VISIBLE_REPLIES)
}

const fetchPet = async () => {
  if (!petId.value) return
  
  loading.value = true
  try {
    const data = await getPetById(petId.value)
    pet.value = {
      id: data.id,
      name: data.name,
      username: data.owner?.nickname || data.owner?.username || t('pet.unknownUser'),
      owner_id: data.owner?.id,
      owner_avatar: data.owner?.avatar_url,
      image: getImageUrl(data.image_url),
      description: data.description,
      likes: data.likes_count || 0,
      views: data.views_count || 0,
      heat_score: data.heat_score || 0,
      comments: data.comments_count || 0,
      is_liked: !!data.is_liked
    }
    totalComments.value = data.comments_count || 0
    isLiked.value = !!data.is_liked
    
    if (userStore.isLoggedIn && pet.value.owner_id && !isOwnPet.value) {
      try {
        const status = await getFollowStatus(pet.value.owner_id)
        isOwnerFollowed.value = status.is_following
      } catch (e) {
        console.error('Failed to get follow status:', e)
      }
    }
    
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
    const data = await getPetComments(petId.value, { 
      skip: (currentPage.value - 1) * PAGE_SIZE, 
      limit: PAGE_SIZE 
    })
    comments.value = (data || []).map(comment => ({
      ...comment,
      user_name: getUsername(comment.user)
    }))
    
    visibleReplyCounts.value.clear()
    expandedComments.value.clear()
    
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
    totalComments.value++
    currentPage.value = 1
    fetchComments()
  } catch (error) {
    console.error('Failed to add comment:', error)
  }
}

const toggleReply = (comment: PetComment) => {
  if (replyingTo.value?.id === comment.id) {
    cancelReply()
    return
  }
  replyingTo.value = comment
  replyingParentId.value = comment.id
  replyingToUserId.value = comment.user?.id || null
  replyContent.value = ''
}

const toggleReplyToReply = (parentComment: PetComment, replyComment: PetComment) => {
  replyingTo.value = parentComment
  replyingParentId.value = parentComment.id
  replyingToUserId.value = replyComment.user?.id || null
  replyContent.value = ''
}

const cancelReply = () => {
  replyingTo.value = null
  replyingParentId.value = null
  replyingToUserId.value = null
  replyContent.value = ''
}

const handleSubmitReply = async () => {
  if (!replyContent.value.trim()) return
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  if (!replyingParentId.value) return
  
  try {
    await addComment(petId.value, {
      content: replyContent.value.trim(),
      parent_id: replyingParentId.value,
      reply_to_user_id: replyingToUserId.value || undefined
    })
    cancelReply()
    pet.value.comments++
    totalComments.value++
    fetchComments()
  } catch (error) {
    console.error('Failed to add reply:', error)
  }
}

const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
    fetchComments()
  }
}

const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
    fetchComments()
  }
}

const canDeleteComment = (comment: PetComment) => {
  if (!userStore.isLoggedIn) return false
  if (userStore.isAdmin) return true
  return comment.user_id === userStore.userId
}

const handleLikeComment = async (comment: PetComment) => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  
  try {
    const response = await likePetComment(comment.id)
    
    comment.is_liked = response.is_liked
    comment.is_disliked = response.is_disliked
    comment.likes_count = response.likes_count
    comment.dislikes_count = response.dislikes_count
  } catch (error) {
    console.error('Failed to like comment:', error)
  }
}

const handleDislikeComment = async (comment: PetComment) => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  
  try {
    const response = await dislikePetComment(comment.id)
    
    comment.is_liked = response.is_liked
    comment.is_disliked = response.is_disliked
    comment.likes_count = response.likes_count
    comment.dislikes_count = response.dislikes_count
  } catch (error) {
    console.error('Failed to dislike comment:', error)
  }
}

const handleDeleteComment = async (comment: PetComment) => {
  if (!confirm('确定要删除这条评论吗？')) return
  
  try {
    await deletePetComment(comment.id)
    
    totalComments.value--
    pet.value.comments = Math.max(0, (pet.value.comments || 0) - 1)
    
    fetchComments()
  } catch (error) {
    console.error('Failed to delete comment:', error)
    alert('删除评论失败')
  }
}

const goBack = () => {
  router.back()
}

const goLogin = () => {
  router.push('/login')
}

const goUserProfile = (userId?: number) => {
  if (userId) {
    router.push(`/users/${userId}`)
  }
}

const toggleOwnerFollow = async () => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  if (!pet.value.owner_id || isOwnPet.value) return
  
  followingLoading.value = true
  try {
    if (isOwnerFollowed.value) {
      await unfollowUser(pet.value.owner_id)
      isOwnerFollowed.value = false
    } else {
      await followUser(pet.value.owner_id)
      isOwnerFollowed.value = true
    }
  } catch (error) {
    console.error('Failed to toggle follow:', error)
  } finally {
    followingLoading.value = false
  }
}

const openShareModal = () => {
  showShareModal.value = true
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

.pet-owner-section {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 10px;
}

.pet-owner {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  transition: opacity 0.2s ease;
}

.pet-owner:hover {
  opacity: 0.8;
}

.owner-avatar {
  width: 45px;
  height: 45px;
  border-radius: 50%;
  overflow: hidden;
  border: 2px solid #ffe4b5;
}

.owner-avatar .avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.owner-avatar-placeholder {
  width: 45px;
  height: 45px;
  border-radius: 50%;
  background: linear-gradient(135deg, #add8e6, #87ceeb);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid #ffe4b5;
}

.owner-avatar-placeholder .avatar-text {
  color: #5c3a21;
  font-weight: bold;
  font-size: 1.2rem;
}

.owner-info {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 3px;
}

.owner-label {
  font-size: 0.8rem;
  color: #8b7355;
}

.owner-name {
  font-size: 0.95rem;
  color: #5c3a21;
  font-weight: 600;
}

.btn-follow {
  padding: 6px 16px;
  font-size: 0.9rem;
  font-weight: 600;
  color: white;
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-follow:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(255, 107, 107, 0.4);
}

.btn-follow:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-following {
  background: linear-gradient(135deg, #a8e6cf 0%, #88d8b0 100%);
  color: #2d5a45;
}

.btn-following:hover:not(:disabled) {
  background: linear-gradient(135deg, #99d9c0 0%, #77c9a0 100%);
}

.btn-share {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 8px 16px;
  font-size: 0.9rem;
  font-weight: 500;
  color: #5c3a21;
  background: linear-gradient(135deg, #fff8e1 0%, #ffecb3 100%);
  border: 2px solid #ffe082;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-share:hover {
  background: linear-gradient(135deg, #ffecb3 0%, #ffe082 100%);
  border-color: #ffd54f;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 204, 0, 0.3);
}

.share-icon {
  font-size: 1rem;
}

.share-text {
  line-height: 1;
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

.replies-section {
  margin-left: 50px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: -10px;
}

.reply-item {
  display: flex;
  gap: 10px;
  padding: 12px;
  background: #f0f8ff;
  border-radius: 10px;
  border: 1px solid #add8e6;
  margin-top: 5px;
}

.comment-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  overflow: hidden;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.reply-item .comment-avatar {
  width: 32px;
  height: 32px;
}

.comment-avatar .avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.comment-avatar .avatar-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #add8e6, #87ceeb);
  display: flex;
  align-items: center;
  justify-content: center;
}

.comment-avatar .avatar-text {
  color: #5c3a21;
  font-weight: bold;
  font-size: 1rem;
}

.reply-item .comment-avatar .avatar-text {
  font-size: 0.85rem;
}

.comment-content {
  flex: 1;
  min-width: 0;
}

.comment-header {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  flex-wrap: wrap;
  gap: 8px;
}

.comment-user {
  font-size: 0.95rem;
  color: #5c3a21;
  font-weight: 600;
}

.reply-indicator {
  font-size: 0.85rem;
  color: #8b7355;
}

.reply-target-user {
  font-weight: 600;
  color: #6bb3d9;
}

.comment-time {
  font-size: 0.8rem;
  color: #8b7355;
  margin-left: auto;
}

.comment-text {
  font-size: 0.95rem;
  color: #5c3a21;
  line-height: 1.5;
  margin: 0;
}

.comment-footer {
  margin-top: 8px;
}

.btn-reply {
  font-size: 0.85rem;
  color: #87ceeb;
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.btn-reply:hover {
  background-color: #e6f3f7;
  color: #6bb3d9;
}

.btn-replying {
  background-color: #e6f3f7;
  color: #6bb3d9;
}

.btn-like,
.btn-dislike {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 0.85rem;
  color: #8b7355;
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.btn-like:hover,
.btn-dislike:hover {
  background-color: #f5deb3;
}

.btn-like.btn-liked,
.btn-dislike.btn-disliked {
  color: #e74c3c;
}

.btn-delete {
  font-size: 0.85rem;
  color: #e74c3c;
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.btn-delete:hover {
  background-color: #ffebee;
}

.reply-input-section {
  margin-top: 12px;
  padding: 12px;
  background: #f0f8ff;
  border-radius: 8px;
  border: 1px solid #add8e6;
}

.reply-hint {
  font-size: 0.85rem;
  color: #8b7355;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.reply-target {
  font-weight: 600;
  color: #6bb3d9;
}

.btn-cancel-reply {
  font-size: 0.8rem;
  color: #999;
  background: none;
  border: none;
  cursor: pointer;
  padding: 2px 6px;
  border-radius: 4px;
  transition: all 0.2s ease;
  margin-left: auto;
}

.btn-cancel-reply:hover {
  background-color: #e0e0e0;
  color: #666;
}

.reply-input {
  width: 100%;
  padding: 8px 12px;
  font-size: 0.9rem;
  border: 1px solid #add8e6;
  border-radius: 8px;
  background-color: white;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
  resize: none;
  font-family: inherit;
  margin-bottom: 8px;
}

.reply-input:focus {
  border-color: #87ceeb;
  box-shadow: 0 0 0 2px rgba(135, 206, 235, 0.3);
}

.reply-actions {
  display: flex;
  justify-content: flex-end;
}

.btn-submit-reply {
  padding: 6px 16px;
  font-size: 0.85rem;
  font-weight: bold;
  color: white;
  background: linear-gradient(135deg, #87ceeb 0%, #6bb3d9 100%);
  border: none;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-submit-reply:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 3px 10px rgba(135, 206, 235, 0.4);
}

.btn-submit-reply:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.reply-expand-section {
  margin-top: 5px;
  display: flex;
  justify-content: flex-start;
}

.btn-expand-replies,
.btn-collapse-replies {
  font-size: 0.85rem;
  color: #6bb3d9;
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px 10px;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.btn-expand-replies:hover,
.btn-collapse-replies:hover {
  background-color: #e6f3f7;
}

.no-comments {
  text-align: center;
  padding: 20px;
  color: #8b7355;
}

.pagination-section {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin-top: 25px;
  padding-top: 20px;
  border-top: 1px dashed #f5deb3;
}

.btn-page {
  padding: 8px 20px;
  font-size: 0.9rem;
  font-weight: 600;
  color: #5c3a21;
  background: #fffaf0;
  border: 2px solid #f5deb3;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-page:hover:not(:disabled) {
  background: #ffe4b5;
  border-color: #87ceeb;
}

.btn-page:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 1rem;
  color: #5c3a21;
}

.page-current {
  font-weight: bold;
  font-size: 1.1rem;
}

.page-separator {
  color: #8b7355;
}

.page-total {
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
