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
          <button class="btn-share" @click="openShareModal">
            <span class="share-icon">🔗</span>
            <span class="share-text">{{ t('common.share') }}</span>
          </button>
          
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
          <div class="author-info" v-if="video.user_id">
            <div class="author-avatar" @click="goUserProfile(video.user_id)">
              <img 
                v-if="video.user?.avatar_url" 
                :src="getAvatarUrl(video.user.avatar_url)" 
                :alt="video.user?.nickname || video.user?.username || 'U'" 
                class="author-avatar-img"
              />
              <template v-else>
                {{ (video.user?.nickname || video.user?.username || 'U')[0].toUpperCase() }}
              </template>
            </div>
            <div class="author-detail">
              <span class="author-name" @click="goUserProfile(video.user_id)">
                {{ video.user?.nickname || video.user?.username || '用户' }}
              </span>
              <span class="upload-time">
                {{ formatDate(video.created_at) }}
              </span>
            </div>
            <button 
              class="btn-follow"
              :class="{ 'btn-following': isOwnerFollowed }"
              @click.stop="toggleOwnerFollow"
              :disabled="followingLoading || isOwnVideo"
              v-if="userStore.isLoggedIn"
            >
              <span v-if="followingLoading">...</span>
              <span v-else-if="isOwnVideo">自己</span>
              <span v-else-if="isOwnerFollowed">已关注</span>
              <span v-else>+ 关注</span>
            </button>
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
      
      <div class="comments-section">
        <h3 class="section-title">评论 ({{ totalComments }})</h3>
        
        <div class="comment-input-section" v-if="userStore.isLoggedIn">
          <textarea 
            v-model="newComment" 
            placeholder="写下你的评论..." 
            class="comment-input"
            rows="3"
            @keyup.enter.prevent="handleAddComment"
          ></textarea>
          <div class="comment-actions">
            <button class="btn-comment" @click="handleAddComment" :disabled="!newComment.trim()">
              发表评论
            </button>
          </div>
        </div>
        
        <div v-if="commentsLoading" class="comments-loading">
          <p>加载评论中...</p>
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
            <p>暂无评论，快来发表第一条评论吧！</p>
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
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { getVideoById, likeVideo, unlikeVideo, getVideoComments, addVideoComment, deleteVideoComment, likeVideoComment, dislikeVideoComment } from '@/api/video'
import { followUser, unfollowUser, getFollowStatus } from '@/api/auth'
import type { Video, VideoComment, UserPublic } from '@/types'
import { getImageUrl } from '@/utils'
import ShareModal from '@/components/ShareModal.vue'

const router = useRouter()
const route = useRoute()
const { t } = useI18n()
const userStore = useUserStore()

const PAGE_SIZE = 10
const DEFAULT_VISIBLE_REPLIES = 1
const EXPAND_INCREMENT = 5

const video = ref<Video | null>(null)
const comments = ref<VideoComment[]>([])
const newComment = ref('')
const loading = ref(true)
const commentsLoading = ref(false)
const totalComments = ref(0)
const currentPage = ref(1)

const replyingTo = ref<VideoComment | null>(null)
const replyingParentId = ref<number | null>(null)
const replyingToUserId = ref<number | null>(null)
const replyContent = ref('')

const expandedComments = ref<Set<number>>(new Set())
const visibleReplyCounts = ref<Map<number, number>>(new Map())

const showShareModal = ref(false)
const isOwnerFollowed = ref(false)
const followingLoading = ref(false)

const videoId = computed(() => parseInt(route.params.id as string))

const isOwnVideo = computed(() => {
  return userStore.isLoggedIn && userStore.userId === video.value?.user_id
})

const totalPages = computed(() => {
  return Math.ceil(totalComments.value / PAGE_SIZE)
})

const shareTitle = computed(() => {
  return video.value?.title || '视频详情'
})

const shareDescription = computed(() => {
  return video.value?.description || ''
})

const shareImageUrl = computed(() => {
  return video.value?.thumbnail_url || ''
})

const shareUrl = computed(() => {
  return window.location.href
})

const goBack = () => {
  router.back()
}

const goUserProfile = (userId?: number) => {
  if (userId) {
    router.push(`/users/${userId}`)
  }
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

const getAvatarUrl = (url?: string) => {
  if (!url) return ''
  return getImageUrl(url)
}

const getUsername = (user?: UserPublic) => {
  if (!user) return '未知用户'
  return user.nickname || user.username || '未知用户'
}

const visibleReplies = (comment: VideoComment) => {
  if (!comment.replies || comment.replies.length === 0) return []
  
  const visibleCount = visibleReplyCounts.value.get(comment.id) ?? DEFAULT_VISIBLE_REPLIES
  return comment.replies.slice(0, visibleCount)
}

const visibleReplyCount = (comment: VideoComment) => {
  return visibleReplyCounts.value.get(comment.id) ?? DEFAULT_VISIBLE_REPLIES
}

const shouldShowExpand = (comment: VideoComment) => {
  if (!comment.replies || comment.replies.length === 0) return false
  return comment.replies.length > DEFAULT_VISIBLE_REPLIES
}

const isExpanded = (comment: VideoComment) => {
  return expandedComments.value.has(comment.id)
}

const expandReplies = (comment: VideoComment) => {
  if (!comment.replies) return
  
  const currentVisible = visibleReplyCounts.value.get(comment.id) ?? DEFAULT_VISIBLE_REPLIES
  const newVisible = Math.min(currentVisible + EXPAND_INCREMENT, comment.replies.length)
  
  visibleReplyCounts.value.set(comment.id, newVisible)
  
  if (newVisible >= comment.replies.length) {
    expandedComments.value.add(comment.id)
  }
}

const collapseReplies = (comment: VideoComment) => {
  expandedComments.value.delete(comment.id)
  visibleReplyCounts.value.set(comment.id, DEFAULT_VISIBLE_REPLIES)
}

const fetchComments = async () => {
  commentsLoading.value = true
  try {
    const data = await getVideoComments(videoId.value, { 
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

const handleAddComment = async () => {
  if (!newComment.value.trim()) return
  if (!userStore.isLoggedIn) {
    alert(t('error.unauthorized'))
    router.push('/login')
    return
  }
  
  try {
    await addVideoComment(videoId.value, { content: newComment.value.trim() })
    newComment.value = ''
    if (video.value) {
      video.value.comments_count = (video.value.comments_count || 0) + 1
    }
    totalComments.value++
    currentPage.value = 1
    fetchComments()
  } catch (error) {
    console.error('Failed to add comment:', error)
  }
}

const toggleReply = (comment: VideoComment) => {
  if (replyingTo.value?.id === comment.id) {
    cancelReply()
    return
  }
  replyingTo.value = comment
  replyingParentId.value = comment.id
  replyingToUserId.value = comment.user?.id || null
  replyContent.value = ''
}

const toggleReplyToReply = (parentComment: VideoComment, replyComment: VideoComment) => {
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
    alert(t('error.unauthorized'))
    router.push('/login')
    return
  }
  if (!replyingParentId.value) return
  
  try {
    await addVideoComment(videoId.value, {
      content: replyContent.value.trim(),
      parent_id: replyingParentId.value,
      reply_to_user_id: replyingToUserId.value || undefined
    })
    cancelReply()
    if (video.value) {
      video.value.comments_count = (video.value.comments_count || 0) + 1
    }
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

const canDeleteComment = (comment: VideoComment) => {
  if (!userStore.isLoggedIn) return false
  if (userStore.isAdmin) return true
  return comment.user_id === userStore.userId
}

const handleLikeComment = async (comment: VideoComment) => {
  if (!userStore.isLoggedIn) {
    alert(t('error.unauthorized'))
    router.push('/login')
    return
  }
  
  try {
    const response = await likeVideoComment(comment.id)
    
    comment.is_liked = response.is_liked
    comment.is_disliked = response.is_disliked
    comment.likes_count = response.likes_count
    comment.dislikes_count = response.dislikes_count
  } catch (error) {
    console.error('Failed to like comment:', error)
  }
}

const handleDislikeComment = async (comment: VideoComment) => {
  if (!userStore.isLoggedIn) {
    alert(t('error.unauthorized'))
    router.push('/login')
    return
  }
  
  try {
    const response = await dislikeVideoComment(comment.id)
    
    comment.is_liked = response.is_liked
    comment.is_disliked = response.is_disliked
    comment.likes_count = response.likes_count
    comment.dislikes_count = response.dislikes_count
  } catch (error) {
    console.error('Failed to dislike comment:', error)
  }
}

const handleDeleteComment = async (comment: VideoComment) => {
  if (!confirm('确定要删除这条评论吗？')) return
  
  try {
    await deleteVideoComment(comment.id)
    
    totalComments.value--
    if (video.value) {
      video.value.comments_count = Math.max(0, (video.value.comments_count || 0) - 1)
    }
    
    fetchComments()
  } catch (error) {
    console.error('Failed to delete comment:', error)
    alert('删除评论失败')
  }
}

const fetchVideoDetail = async () => {
  loading.value = true
  
  try {
    const data = await getVideoById(videoId.value)
    video.value = data as unknown as Video
    if (video.value && video.value.comments_count) {
      totalComments.value = video.value.comments_count
    }
    
    if (userStore.isLoggedIn && video.value?.user_id && !isOwnVideo.value) {
      try {
        const status = await getFollowStatus(video.value.user_id)
        isOwnerFollowed.value = status.is_following
      } catch (e) {
        console.error('Failed to get follow status:', e)
      }
    }
    
    fetchComments()
  } catch (error) {
    console.error('Failed to fetch video:', error)
    alert(t('video.videoNotFound'))
  } finally {
    loading.value = false
  }
}

const openShareModal = () => {
  showShareModal.value = true
}

const toggleOwnerFollow = async () => {
  if (!userStore.isLoggedIn) {
    alert(t('error.unauthorized'))
    router.push('/login')
    return
  }
  if (!video.value?.user_id || isOwnVideo.value) return
  
  followingLoading.value = true
  try {
    if (isOwnerFollowed.value) {
      await unfollowUser(video.value.user_id)
      isOwnerFollowed.value = false
    } else {
      await followUser(video.value.user_id)
      isOwnerFollowed.value = true
    }
  } catch (error) {
    console.error('Failed to toggle follow:', error)
  } finally {
    followingLoading.value = false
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
  margin-left: 10px;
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
  overflow: hidden;
  flex-shrink: 0;
  cursor: pointer;
  transition: opacity 0.2s ease;
}

.author-avatar:hover {
  opacity: 0.8;
}

.author-avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.author-detail {
  display: flex;
  flex-direction: column;
}

.author-name {
  font-weight: 600;
  color: #5c3a21;
  cursor: pointer;
  transition: opacity 0.2s ease;
}

.author-name:hover {
  opacity: 0.8;
}

.upload-time {
  font-size: 0.85rem;
  color: #999;
}

.btn-follow {
  margin-left: 15px;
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

.comments-section {
  padding: 30px;
  border-top: 1px solid #f0f0f0;
}

.comments-section .section-title {
  margin-bottom: 20px;
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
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

.no-comments {
  text-align: center;
  padding: 20px;
  color: #8b7355;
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
  .video-detail-page {
    padding: 20px;
  }
  
  .video-info-section {
    padding: 20px;
  }
  
  .comments-section {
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
  
  .replies-section {
    margin-left: 30px;
  }
}
</style>
