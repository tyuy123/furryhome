<template>
  <div class="messages-page">
    <div class="messages-container">
      <div class="conversations-sidebar" :class="{ 'sidebar-hidden': isMobile && activeConversationId }">
        <div class="sidebar-header">
          <h2>私信</h2>
          <div class="unread-badge" v-if="unreadCount > 0">{{ unreadCount }}</div>
        </div>
        
        <div class="conversations-list" v-loading="loadingConversations">
          <div 
            v-for="conv in conversations" 
            :key="conv.id"
            class="conversation-item"
            :class="{ active: conv.id === activeConversationId }"
            @click="selectConversation(conv)"
          >
            <div class="conversation-avatar">
              <img 
                v-if="conv.other_user_avatar_url" 
                :src="getAvatarUrl(conv.other_user_avatar_url)" 
                :alt="conv.other_user_nickname"
              />
              <span v-else>{{ (conv.other_user_nickname || 'U')[0].toUpperCase() }}</span>
            </div>
            <div class="conversation-info">
              <div class="conversation-top">
                <span class="conversation-name">{{ conv.other_user_nickname || '用户' }}</span>
                <span class="conversation-time">{{ formatTime(conv.last_message_at) }}</span>
              </div>
              <div class="conversation-preview">
                <span class="preview-text">{{ conv.last_message || '暂无消息' }}</span>
                <span class="unread-count" v-if="conv.unread_count > 0">{{ conv.unread_count }}</span>
              </div>
            </div>
          </div>
          
          <div v-if="!loadingConversations && conversations.length === 0" class="empty-conversations">
            <div class="empty-icon">💬</div>
            <p>暂无私信</p>
            <p class="empty-hint">去用户主页和TA打招呼吧~</p>
          </div>
        </div>
      </div>
      
      <div class="chat-area" :class="{ 'chat-expanded': isMobile && activeConversationId }">
        <template v-if="activeConversation">
          <div class="chat-header">
            <button v-if="isMobile" class="back-btn" @click="backToList">← 返回</button>
            <div class="chat-user-info" @click="goToUserProfile">
              <div class="chat-avatar">
                <img 
                  v-if="activeConversation.other_user_avatar_url" 
                  :src="getAvatarUrl(activeConversation.other_user_avatar_url)" 
                  :alt="activeConversation.other_user_nickname"
                />
                <span v-else>{{ (activeConversation.other_user_nickname || 'U')[0].toUpperCase() }}</span>
              </div>
              <span class="chat-user-name">{{ activeConversation.other_user_nickname || '用户' }}</span>
            </div>
          </div>
          
          <div class="chat-messages" ref="messagesContainer">
            <div 
              v-for="msg in messages" 
              :key="msg.id"
              class="message-item"
              :class="{ 'message-self': msg.sender_id === currentUserId }"
            >
              <div class="message-avatar" @click="goToUserDetail(msg.sender_id)">
                <template v-if="msg.sender_id === currentUserId">
                  <img 
                    v-if="currentUserAvatar" 
                    :src="getAvatarUrl(currentUserAvatar)" 
                    :alt="currentUserNickname"
                  />
                  <span v-else>{{ (currentUserNickname || '我')[0].toUpperCase() }}</span>
                </template>
                <template v-else>
                  <img 
                    v-if="activeConversation.other_user_avatar_url" 
                    :src="getAvatarUrl(activeConversation.other_user_avatar_url)" 
                    :alt="activeConversation.other_user_nickname"
                  />
                  <span v-else>{{ (activeConversation.other_user_nickname || 'U')[0].toUpperCase() }}</span>
                </template>
              </div>
              <div class="message-content">
                <div class="message-bubble">
                  {{ msg.content }}
                </div>
                <div class="message-time">{{ formatMessageTime(msg.created_at) }}</div>
              </div>
            </div>
            
            <div v-if="loadingMessages" class="loading-messages">
              <div class="loading-spinner"></div>
            </div>
          </div>
          
          <div class="chat-input-area">
            <textarea 
              v-model="messageInput"
              placeholder="输入消息..."
              class="message-input"
              @keydown.enter.exact="sendMessage"
              :disabled="sending"
            ></textarea>
            <button 
              class="send-btn"
              :class="{ 'sending': sending }"
              @click="sendMessage"
              :disabled="!messageInput.trim() || sending"
            >
              {{ sending ? '发送中...' : '发送' }}
            </button>
          </div>
        </template>
        
        <template v-else>
          <div class="empty-chat">
            <div class="empty-chat-icon">💬</div>
            <h3>选择一个对话开始聊天</h3>
            <p>或者去用户主页点击"私信"按钮开始新对话</p>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores'
import {
  getConversations,
  getConversationDetail,
  getOrCreateConversation,
  getUnreadCount,
  sendMessage as sendMsg,
  replyMessage
} from '@/api/message'
import { getImageUrl } from '@/utils'
import type { MessageConversation, Message } from '@/types'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loadingConversations = ref(false)
const loadingMessages = ref(false)
const sending = ref(false)
const conversations = ref<MessageConversation[]>([])
const activeConversationId = ref<number | null>(null)
const messages = ref<Message[]>([])
const messageInput = ref('')
const unreadCount = ref(0)
const messagesContainer = ref<HTMLElement | null>(null)

const isMobile = ref(window.innerWidth < 768)

const currentUserId = computed(() => userStore.userId)
const currentUserNickname = computed(() => userStore.userInfo?.nickname || userStore.userInfo?.username || '我')
const currentUserAvatar = computed(() => userStore.userInfo?.avatar_url || '')

const activeConversation = computed(() => {
  return conversations.value.find(c => c.id === activeConversationId.value) || null
})

const getAvatarUrl = (url: string) => {
  return getImageUrl(url) || ''
}

const formatTime = (time: string) => {
  if (!time) return ''
  const date = new Date(time)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  if (diff < 604800000) {
    const days = ['日', '一', '二', '三', '四', '五', '六']
    return `周${days[date.getDay()]}`
  }
  return date.toLocaleDateString('zh-CN', { month: 'numeric', day: 'numeric' })
}

const formatMessageTime = (time: string) => {
  if (!time) return ''
  const date = new Date(time)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

const fetchConversations = async () => {
  loadingConversations.value = true
  try {
    const res = await getConversations({ skip: 0, limit: 100 })
    conversations.value = res.data || []
    
    try {
      const unreadRes = await getUnreadCount()
      unreadCount.value = unreadRes.unread_count || 0
    } catch (e) {
      console.error('Failed to get unread count:', e)
    }
  } catch (e) {
    console.error('Failed to fetch conversations:', e)
  } finally {
    loadingConversations.value = false
  }
}

const selectConversation = async (conv: MessageConversation) => {
  activeConversationId.value = conv.id
  
  loadingMessages.value = true
  try {
    const res = await getConversationDetail(conv.id, { skip: 0, limit: 100 })
    messages.value = res.messages || []
    
    nextTick(() => {
      if (messagesContainer.value) {
        messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
      }
    })
  } catch (e) {
    console.error('Failed to fetch messages:', e)
  } finally {
    loadingMessages.value = false
  }
}

const sendMessage = async () => {
  if (!messageInput.value.trim() || !activeConversationId.value) return
  
  sending.value = true
  try {
    const msg = await replyMessage(activeConversationId.value, messageInput.value.trim())
    messages.value.push(msg)
    messageInput.value = ''
    
    nextTick(() => {
      if (messagesContainer.value) {
        messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
      }
    })
    
    await fetchConversations()
  } catch (e) {
    console.error('Failed to send message:', e)
    alert('发送失败，请重试')
  } finally {
    sending.value = false
  }
}

const goToUserProfile = () => {
  if (activeConversation.value) {
    router.push(`/users/${activeConversation.value.other_user_id}`)
  }
}

const goToUserDetail = (userId: number) => {
  if (userId !== currentUserId.value) {
    router.push(`/users/${userId}`)
  }
}

const backToList = () => {
  activeConversationId.value = null
}

const handleResize = () => {
  isMobile.value = window.innerWidth < 768
}

onMounted(async () => {
  if (!userStore.isLoggedIn) {
    router.push({ path: '/login', query: { redirect: route.fullPath } })
    return
  }
  
  window.addEventListener('resize', handleResize)
  await fetchConversations()
  
  const targetUserId = route.query.userId ? Number(route.query.userId) : null
  if (targetUserId && targetUserId !== currentUserId.value) {
    loadingMessages.value = true
    try {
      const res = await getOrCreateConversation(targetUserId)
      activeConversationId.value = res.conversation.id
      messages.value = res.messages || []
      
      nextTick(() => {
        if (messagesContainer.value) {
          messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
        }
      })
      
      await fetchConversations()
    } catch (e) {
      console.error('Failed to create conversation:', e)
    } finally {
      loadingMessages.value = false
    }
  }
})
</script>

<style scoped lang="css">
.messages-page {
  min-height: calc(100vh - 70px);
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
  padding: 20px;
}

.messages-container {
  max-width: 1200px;
  margin: 0 auto;
  height: calc(100vh - 110px);
  min-height: 600px;
  display: flex;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

.conversations-sidebar {
  width: 320px;
  border-right: 1px solid #e8e8e8;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #e8e8e8;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.sidebar-header h2 {
  font-size: 20px;
  font-weight: 600;
  color: #333;
  margin: 0;
}

.unread-badge {
  background: #ff4d4f;
  color: white;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 10px;
  font-weight: 500;
}

.conversations-list {
  flex: 1;
  overflow-y: auto;
}

.conversation-item {
  display: flex;
  padding: 16px;
  cursor: pointer;
  transition: background 0.2s;
  border-bottom: 1px solid #f0f0f0;
}

.conversation-item:hover {
  background: #fafafa;
}

.conversation-item.active {
  background: #e6f4ff;
  border-left: 3px solid #1890ff;
}

.conversation-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 18px;
  flex-shrink: 0;
  overflow: hidden;
}

.conversation-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.conversation-info {
  flex: 1;
  margin-left: 12px;
  min-width: 0;
}

.conversation-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.conversation-name {
  font-weight: 600;
  color: #333;
  font-size: 15px;
}

.conversation-time {
  font-size: 12px;
  color: #999;
  flex-shrink: 0;
  margin-left: 8px;
}

.conversation-preview {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.preview-text {
  color: #666;
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.unread-count {
  background: #ff4d4f;
  color: white;
  font-size: 11px;
  min-width: 18px;
  height: 18px;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-left: 8px;
  flex-shrink: 0;
}

.empty-conversations {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  text-align: center;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-conversations p {
  color: #666;
  margin: 4px 0;
}

.empty-hint {
  font-size: 13px;
  color: #999 !important;
}

.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.chat-header {
  padding: 16px 24px;
  border-bottom: 1px solid #e8e8e8;
  display: flex;
  align-items: center;
  flex-shrink: 0;
}

.back-btn {
  display: none;
  background: none;
  border: none;
  font-size: 18px;
  color: #666;
  cursor: pointer;
  margin-right: 12px;
  padding: 4px 8px;
}

.back-btn:hover {
  color: #1890ff;
}

.chat-user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.chat-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  overflow: hidden;
}

.chat-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.chat-user-name {
  margin-left: 12px;
  font-weight: 600;
  color: #333;
  font-size: 16px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f8f9fa;
}

.message-item {
  display: flex;
  margin-bottom: 16px;
}

.message-item.message-self {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 14px;
  flex-shrink: 0;
  cursor: pointer;
  overflow: hidden;
}

.message-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.message-content {
  max-width: 70%;
  margin: 0 12px;
}

.message-item.message-self .message-content {
  text-align: right;
}

.message-bubble {
  display: inline-block;
  padding: 12px 16px;
  border-radius: 18px;
  background: white;
  color: #333;
  line-height: 1.5;
  word-break: break-word;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.message-item.message-self .message-bubble {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.message-time {
  font-size: 11px;
  color: #999;
  margin-top: 4px;
}

.loading-messages {
  display: flex;
  justify-content: center;
  padding: 20px;
}

.loading-spinner {
  width: 24px;
  height: 24px;
  border: 2px solid #e8e8e8;
  border-top-color: #1890ff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.chat-input-area {
  padding: 16px 24px;
  border-top: 1px solid #e8e8e8;
  display: flex;
  align-items: flex-end;
  gap: 12px;
  background: white;
  flex-shrink: 0;
}

.message-input {
  flex: 1;
  min-height: 40px;
  max-height: 120px;
  padding: 10px 16px;
  border: 1px solid #e0e0e0;
  border-radius: 20px;
  font-size: 14px;
  resize: none;
  outline: none;
  background: #fafafa;
  line-height: 1.5;
}

.message-input:focus {
  border-color: #1890ff;
  background: white;
}

.send-btn {
  padding: 10px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.send-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.send-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.empty-chat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f8f9fa;
  padding: 40px;
}

.empty-chat-icon {
  font-size: 64px;
  margin-bottom: 20px;
}

.empty-chat h3 {
  font-size: 18px;
  color: #333;
  margin: 0 0 8px 0;
}

.empty-chat p {
  color: #999;
  font-size: 14px;
}

@media (max-width: 768px) {
  .messages-page {
    padding: 10px;
  }
  
  .messages-container {
    height: calc(100vh - 90px);
    min-height: auto;
  }
  
  .conversations-sidebar {
    width: 100%;
    position: absolute;
    height: 100%;
    background: white;
    z-index: 10;
  }
  
  .conversations-sidebar.sidebar-hidden {
    display: none;
  }
  
  .chat-area {
    width: 100%;
  }
  
  .chat-area.chat-expanded {
    position: absolute;
    width: 100%;
    height: 100%;
    z-index: 20;
    background: white;
  }
  
  .back-btn {
    display: block;
  }
  
  .message-content {
    max-width: 80%;
  }
  
  .chat-input-area {
    padding: 12px;
  }
  
  .send-btn {
    padding: 8px 16px;
  }
}
</style>
