<template>
  <div class="support-chat-page">
    <div class="chat-container">
      <div class="chat-header">
        <div class="header-info">
          <div class="support-avatar">
            <el-icon size="24"><Headset /></el-icon>
          </div>
          <div class="header-text">
            <h3>在线客服</h3>
            <div class="status-indicator" :class="isAdminOnline ? 'online' : 'offline'">
              {{ isAdminOnline ? '客服在线' : '等待客服接入' }}
            </div>
          </div>
        </div>
        <div class="header-actions">
          <el-button 
            v-if="currentSession && currentSession.status !== 'closed'" 
            type="danger" 
            text 
            @click="handleCloseSession"
          >
            结束会话
          </el-button>
        </div>
      </div>

      <div class="chat-messages" ref="messagesContainer">
        <div v-if="!currentSession" class="welcome-message">
          <div class="welcome-icon">
            <el-icon size="48"><ChatDotRound /></el-icon>
          </div>
          <h3>欢迎使用在线客服</h3>
          <p>请描述您遇到的问题，我们会尽快为您解答</p>
          <el-button type="primary" @click="initSession">
            开始咨询
          </el-button>
        </div>

        <template v-else>
          <div 
            v-for="msg in messages" 
            :key="msg.id"
            class="message-item"
            :class="{ 'message-self': msg.sender_type === 'user' }"
          >
            <div class="message-avatar">
              <el-avatar v-if="msg.sender_type === 'user'" :size="36">
                <el-icon><User /></el-icon>
              </el-avatar>
              <el-avatar v-else :size="36" class="support-avatar-small">
                <el-icon><Headset /></el-icon>
              </el-avatar>
            </div>
            <div class="message-content">
              <div class="message-bubble">
                {{ msg.content }}
              </div>
              <div class="message-time">{{ formatTime(msg.created_at) }}</div>
            </div>
          </div>

          <div v-if="isTyping && typingUserType === 'admin'" class="typing-indicator">
            <div class="typing-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
            <span class="typing-text">客服正在输入...</span>
          </div>

          <div v-if="loadingMessages" class="loading-messages">
            <el-icon class="is-loading" size="24"><Loading /></el-icon>
          </div>
        </template>
      </div>

      <div v-if="currentSession" class="chat-input-area">
        <textarea
          v-model="messageInput"
          placeholder="输入消息..."
          class="message-input"
          @keydown.enter.exact.prevent="handleSend"
          @input="handleInput"
          :disabled="currentSession.status === 'closed'"
        ></textarea>
        <el-button
          type="primary"
          class="send-btn"
          @click="handleSend"
          :disabled="!messageInput.trim() || currentSession.status === 'closed'"
        >
          发送
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, nextTick, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ChatDotRound,
  Headset,
  User,
  Loading
} from '@element-plus/icons-vue'
import { useUserStore } from '@/stores'
import {
  createSupportSession,
  getSupportSessionDetail,
  closeSupportSession,
  userSupportWs
} from '@/api/support'
import type { SupportMessage, SupportSession } from '@/types'

const router = useRouter()
const userStore = useUserStore()

const messagesContainer = ref<HTMLElement | null>(null)
const messageInput = ref('')
const messages = ref<SupportMessage[]>([])
const currentSession = ref<SupportSession | null>(null)
const isAdminOnline = ref(false)
const isTyping = ref(false)
const typingUserType = ref<'user' | 'admin'>('user')
const loadingMessages = ref(false)
const typingTimer = ref<ReturnType<typeof setTimeout> | null>(null)

const initSession = async () => {
  try {
    loadingMessages.value = true
    const res = await createSupportSession({ subject: '用户咨询' })
    currentSession.value = res.session
    
    connectWebSocket()
    
    await loadMessages()
  } catch (error) {
    console.error('创建会话失败:', error)
    ElMessage.error('创建会话失败，请稍后重试')
  } finally {
    loadingMessages.value = false
  }
}

const connectWebSocket = () => {
  const token = localStorage.getItem('token')
  if (!token) {
    router.push('/login')
    return
  }
  
  userSupportWs.onMessage = handleWebSocketMessage
  userSupportWs.onConnected = () => {
    console.log('WebSocket 已连接')
  }
  userSupportWs.onDisconnected = () => {
    console.log('WebSocket 已断开')
    isAdminOnline.value = false
  }
  
  userSupportWs.connect(token.replace('Bearer ', ''))
}

const handleWebSocketMessage = (msg: any) => {
  if (msg.type === 'connected') {
    isAdminOnline.value = msg.has_admin || false
  } else if (msg.type === 'message') {
    const newMessage: SupportMessage = {
      id: msg.id || Date.now(),
      session_id: msg.session_id,
      sender_type: msg.sender_type,
      sender_id: msg.sender_id,
      content: msg.content,
      is_read: msg.is_read || false,
      created_at: msg.created_at || new Date().toISOString()
    }
    
    if (msg.sender_type === 'admin') {
      messages.value.push(newMessage)
      scrollToBottom()
    }
  } else if (msg.type === 'session_update') {
    if (msg.action === 'assigned') {
      isAdminOnline.value = true
      ElMessage.success('客服已接入，正在为您服务')
    } else if (msg.action === 'closed') {
      if (currentSession.value) {
        currentSession.value.status = 'closed'
      }
      ElMessage.info('会话已结束')
    }
  } else if (msg.type === 'typing') {
    if (msg.is_typing) {
      isTyping.value = true
      typingUserType.value = 'admin'
      scrollToBottom()
    } else {
      isTyping.value = false
    }
  }
}

const loadMessages = async () => {
  if (!currentSession.value) return
  
  loadingMessages.value = true
  try {
    const res = await getSupportSessionDetail(currentSession.value.id)
    messages.value = res.messages || []
    scrollToBottom()
  } catch (error) {
    console.error('加载消息失败:', error)
  } finally {
    loadingMessages.value = false
  }
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

const handleInput = () => {
  if (!currentSession.value) return
  
  if (typingTimer.value) {
    clearTimeout(typingTimer.value)
  }
  
  userSupportWs.sendTyping(currentSession.value.id, true)
  
  typingTimer.value = setTimeout(() => {
    userSupportWs.sendTyping(currentSession.value.id, false)
  }, 2000)
}

const handleSend = () => {
  const content = messageInput.value.trim()
  if (!content || !currentSession.value) return
  
  const newMessage: SupportMessage = {
    id: Date.now(),
    session_id: currentSession.value.id,
    sender_type: 'user',
    sender_id: userStore.userId,
    content: content,
    is_read: false,
    created_at: new Date().toISOString()
  }
  
  messages.value.push(newMessage)
  messageInput.value = ''
  scrollToBottom()
  
  userSupportWs.sendMessage(currentSession.value.id, content)
  
  if (typingTimer.value) {
    clearTimeout(typingTimer.value)
    typingTimer.value = null
  }
  userSupportWs.sendTyping(currentSession.value.id, false)
}

const handleCloseSession = async () => {
  if (!currentSession.value) return
  
  try {
    await ElMessageBox.confirm('确定要结束当前会话吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await closeSupportSession(currentSession.value.id)
    currentSession.value.status = 'closed'
    ElMessage.success('会话已结束')
    
    userSupportWs.disconnect()
  } catch {
    // 用户取消
  }
}

const formatTime = (time: string) => {
  if (!time) return ''
  const date = new Date(time)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

onMounted(async () => {
  const token = localStorage.getItem('token')
  if (!token) {
    router.push('/login')
    return
  }
})

onUnmounted(() => {
  userSupportWs.disconnect()
  if (typingTimer.value) {
    clearTimeout(typingTimer.value)
  }
})
</script>

<style scoped lang="css">
.support-chat-page {
  min-height: calc(100vh - 70px);
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
  padding: 20px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.chat-container {
  width: 100%;
  max-width: 800px;
  height: calc(100vh - 150px);
  min-height: 500px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.08);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-header {
  padding: 16px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.support-avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
}

.support-avatar-small {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.header-text h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.status-indicator {
  font-size: 12px;
  opacity: 0.85;
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-indicator::before {
  content: '';
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ffd700;
}

.status-indicator.online::before {
  background: #52c41a;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f8f9fa;
}

.welcome-message {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: #666;
}

.welcome-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-bottom: 20px;
}

.welcome-message h3 {
  margin: 0 0 10px 0;
  color: #333;
}

.welcome-message p {
  margin: 0 0 20px 0;
  color: #999;
}

.message-item {
  display: flex;
  margin-bottom: 20px;
}

.message-item.message-self {
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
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

.typing-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
}

.typing-dots {
  display: flex;
  gap: 4px;
  padding: 12px 16px;
  background: white;
  border-radius: 18px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.typing-dots span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #667eea;
  animation: typing 1.4s infinite;
}

.typing-dots span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-dots span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-4px);
    opacity: 1;
  }
}

.typing-text {
  font-size: 12px;
  color: #999;
}

.loading-messages {
  display: flex;
  justify-content: center;
  padding: 20px;
}

.loading-messages .el-icon {
  color: #667eea;
}

.chat-input-area {
  padding: 16px 20px;
  background: white;
  border-top: 1px solid #e8e8e8;
  display: flex;
  gap: 12px;
  flex-shrink: 0;
}

.message-input {
  flex: 1;
  min-height: 44px;
  max-height: 120px;
  padding: 10px 16px;
  border: 1px solid #e0e0e0;
  border-radius: 22px;
  font-size: 14px;
  resize: none;
  outline: none;
  background: #fafafa;
  line-height: 1.5;
}

.message-input:focus {
  border-color: #667eea;
  background: white;
}

.message-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.send-btn {
  min-width: 80px;
  height: 44px;
  border-radius: 22px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  font-weight: 500;
}

.send-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.send-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .support-chat-page {
    padding: 0;
  }
  
  .chat-container {
    height: 100vh;
    border-radius: 0;
    max-width: none;
  }
  
  .message-content {
    max-width: 80%;
  }
}
</style>
