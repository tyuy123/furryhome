<template>
  <div class="support-management-page">
    <el-card class="header-card">
      <div class="header-content">
        <div class="header-left">
          <h2>客服管理</h2>
          <el-tag v-if="unreadCount > 0" type="danger" effect="dark">
            待处理: {{ unreadCount }}
          </el-tag>
        </div>
        <div class="header-right">
          <div class="connection-status" :class="wsConnected ? 'connected' : 'disconnected'">
            <span class="status-dot"></span>
            <span class="status-text">{{ wsConnected ? '实时连接中' : '连接已断开' }}</span>
          </div>
          <el-button type="primary" @click="refreshSessions">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </div>
    </el-card>

    <div class="content-container">
      <div class="sessions-panel">
        <el-tabs v-model="activeTab" @tab-change="handleTabChange">
          <el-tab-pane label="待处理" name="pending">
            <div class="session-list" v-loading="loadingSessions">
              <div
                v-for="session in pendingSessions"
                :key="session.id"
                class="session-item"
                :class="{ active: currentSession?.id === session.id }"
                @click="selectSession(session)"
              >
                <div class="session-header">
                  <div class="user-info">
                    <el-avatar :size="36" :src="session.user_avatar_url ? getImageUrl(session.user_avatar_url) : ''">
                      {{ (session.user_nickname || 'U')[0].toUpperCase() }}
                    </el-avatar>
                    <div class="user-text">
                      <span class="user-name">{{ session.user_nickname || '用户' }}</span>
                      <span class="user-id">ID: {{ session.user_id }}</span>
                    </div>
                  </div>
                  <div class="session-meta">
                    <el-tag type="warning" size="small">待接入</el-tag>
                    <span class="session-time">{{ formatTime(session.last_message_at) }}</span>
                  </div>
                </div>
                <div class="session-preview">
                  <span class="preview-text">{{ session.last_message || '用户发起咨询' }}</span>
                  <el-badge v-if="session.unread_count > 0" :value="session.unread_count" :max="99" class="unread-badge" />
                </div>
              </div>

              <el-empty v-if="pendingSessions.length === 0 && !loadingSessions" description="暂无待处理会话" />
            </div>
          </el-tab-pane>

          <el-tab-pane label="处理中" name="active">
            <div class="session-list" v-loading="loadingSessions">
              <div
                v-for="session in activeSessions"
                :key="session.id"
                class="session-item"
                :class="{ active: currentSession?.id === session.id }"
                @click="selectSession(session)"
              >
                <div class="session-header">
                  <div class="user-info">
                    <el-avatar :size="36" :src="session.user_avatar_url ? getImageUrl(session.user_avatar_url) : ''">
                      {{ (session.user_nickname || 'U')[0].toUpperCase() }}
                    </el-avatar>
                    <div class="user-text">
                      <span class="user-name">{{ session.user_nickname || '用户' }}</span>
                      <span class="user-id">ID: {{ session.user_id }}</span>
                    </div>
                  </div>
                  <div class="session-meta">
                    <el-tag type="primary" size="small">处理中</el-tag>
                    <span class="session-time">{{ formatTime(session.last_message_at) }}</span>
                  </div>
                </div>
                <div class="session-preview">
                  <span class="preview-text">{{ session.last_message || '暂无消息' }}</span>
                  <el-badge v-if="session.unread_count > 0" :value="session.unread_count" :max="99" class="unread-badge" />
                </div>
              </div>

              <el-empty v-if="activeSessions.length === 0 && !loadingSessions" description="暂无处理中的会话" />
            </div>
          </el-tab-pane>

          <el-tab-pane label="已关闭" name="closed">
            <div class="session-list" v-loading="loadingSessions">
              <div
                v-for="session in closedSessions"
                :key="session.id"
                class="session-item"
                :class="{ active: currentSession?.id === session.id }"
                @click="selectSession(session)"
              >
                <div class="session-header">
                  <div class="user-info">
                    <el-avatar :size="36" :src="session.user_avatar_url ? getImageUrl(session.user_avatar_url) : ''">
                      {{ (session.user_nickname || 'U')[0].toUpperCase() }}
                    </el-avatar>
                    <div class="user-text">
                      <span class="user-name">{{ session.user_nickname || '用户' }}</span>
                      <span class="user-id">ID: {{ session.user_id }}</span>
                    </div>
                  </div>
                  <div class="session-meta">
                    <el-tag type="info" size="small">已关闭</el-tag>
                    <span class="session-time">{{ formatTime(session.last_message_at) }}</span>
                  </div>
                </div>
                <div class="session-preview">
                  <span class="preview-text">{{ session.last_message || '会话已结束' }}</span>
                </div>
              </div>

              <el-empty v-if="closedSessions.length === 0 && !loadingSessions" description="暂无已关闭会话" />
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>

      <div class="chat-panel">
        <template v-if="currentSession">
          <div class="chat-header">
            <div class="chat-info">
              <el-avatar :size="40" :src="currentSession.user_avatar_url ? getImageUrl(currentSession.user_avatar_url) : ''">
                {{ (currentSession.user_nickname || 'U')[0].toUpperCase() }}
              </el-avatar>
              <div class="chat-text">
                <h3>{{ currentSession.user_nickname || '用户' }} <span class="user-id-small">(ID: {{ currentSession.user_id }})</span></h3>
                <span class="session-status">
                  状态: 
                  <el-tag :type="getStatusTagType(currentSession.status)" size="small">
                    {{ getStatusText(currentSession.status) }}
                  </el-tag>
                </span>
              </div>
            </div>
            <div class="chat-actions">
              <template v-if="currentSession.status === 'pending'">
                <el-button type="primary" @click="assignSession">
                  <el-icon><ChatDotRound /></el-icon>
                  接入会话
                </el-button>
              </template>
              <template v-else-if="currentSession.status === 'active'">
                <el-button type="danger" @click="closeSession">
                  <el-icon><CircleClose /></el-icon>
                  结束会话
                </el-button>
              </template>
            </div>
          </div>

          <div class="chat-messages" ref="messagesContainer">
            <div
              v-for="msg in messages"
              :key="msg.id"
              class="message-item"
              :class="{ 'message-self': msg.sender_type === 'admin' }"
            >
              <div class="message-avatar">
                <el-avatar v-if="msg.sender_type === 'admin'" :size="32">
                  <el-icon><Headset /></el-icon>
                </el-avatar>
                <el-avatar v-else :size="32" :src="currentSession.user_avatar_url ? getImageUrl(currentSession.user_avatar_url) : ''">
                  {{ (currentSession.user_nickname || 'U')[0].toUpperCase() }}
                </el-avatar>
              </div>
              <div class="message-content">
                <div class="message-bubble">
                  {{ msg.content }}
                </div>
                <div class="message-time">{{ formatTime(msg.created_at) }}</div>
              </div>
            </div>

            <div v-if="isTyping && typingUserType === 'user'" class="typing-indicator">
              <div class="typing-dots">
                <span></span>
                <span></span>
                <span></span>
              </div>
              <span class="typing-text">用户正在输入...</span>
            </div>

            <div v-if="loadingMessages" class="loading-messages">
              <el-icon class="is-loading" size="24"><Loading /></el-icon>
            </div>
          </div>

          <div v-if="currentSession.status !== 'closed'" class="chat-input-area">
            <textarea
              v-model="messageInput"
              placeholder="输入回复内容..."
              class="message-input"
              @keydown.enter.exact.prevent="handleSend"
              @input="handleInput"
            ></textarea>
            <el-button
              type="primary"
              class="send-btn"
              @click="handleSend"
              :disabled="!messageInput.trim()"
            >
              发送
            </el-button>
          </div>

          <div v-else class="chat-closed-notice">
            <el-icon size="48" color="#909399"><CircleClose /></el-icon>
            <p>该会话已结束</p>
          </div>
        </template>

        <el-empty v-else description="请选择一个会话查看详情">
          <template #image>
            <el-icon size="80" color="#c0c4cc"><ChatDotRound /></el-icon>
          </template>
        </el-empty>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, onMounted, onUnmounted } from 'vue'
import { useUserStore } from '@/stores'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ChatDotRound,
  Refresh,
  Headset,
  CircleClose,
  Loading
} from '@element-plus/icons-vue'
import {
  getAdminSupportSessions,
  getAdminSupportSessionDetail,
  assignSupportSession,
  closeAdminSupportSession,
  getAdminSupportUnreadCount,
  adminSupportWs
} from '@/api/support'
import { getImageUrl } from '@/utils'
import type { SupportSession, SupportMessage } from '@/types'

const userStore = useUserStore()

const activeTab = ref('pending')
const loadingSessions = ref(false)
const loadingMessages = ref(false)
const wsConnected = ref(false)
const unreadCount = ref(0)
const currentSession = ref<SupportSession | null>(null)
const messages = ref<SupportMessage[]>([])
const messageInput = ref('')
const isTyping = ref(false)
const typingUserType = ref<'user' | 'admin'>('user')
const messagesContainer = ref<HTMLElement | null>(null)
const typingTimer = ref<ReturnType<typeof setTimeout> | null>(null)

const allSessions = ref<SupportSession[]>([])

const pendingSessions = computed(() => 
  allSessions.value.filter(s => s.status === 'pending')
)

const activeSessions = computed(() => 
  allSessions.value.filter(s => s.status === 'active')
)

const closedSessions = computed(() => 
  allSessions.value.filter(s => s.status === 'closed')
)

const refreshSessions = async () => {
  loadingSessions.value = true
  try {
    const res = await getAdminSupportSessions()
    allSessions.value = res.data || []
    
    const unreadRes = await getAdminSupportUnreadCount()
    unreadCount.value = unreadRes.unread_count || 0
  } catch (error) {
    console.error('加载会话列表失败:', error)
    ElMessage.error('加载会话列表失败')
  } finally {
    loadingSessions.value = false
  }
}

const loadMessages = async () => {
  if (!currentSession.value) return
  
  loadingMessages.value = true
  try {
    const res = await getAdminSupportSessionDetail(currentSession.value.id)
    messages.value = res.messages || []
    currentSession.value = res.session
    scrollToBottom()
  } catch (error) {
    console.error('加载消息失败:', error)
  } finally {
    loadingMessages.value = false
  }
}

const connectWebSocket = () => {
  const token = localStorage.getItem('token')
  if (!token) return
  
  adminSupportWs.onMessage = handleWebSocketMessage
  adminSupportWs.onConnected = () => {
    console.log('管理端 WebSocket 已连接')
    wsConnected.value = true
  }
  adminSupportWs.onDisconnected = () => {
    console.log('管理端 WebSocket 已断开')
    wsConnected.value = false
  }
  
  adminSupportWs.connect(token.replace('Bearer ', ''))
}

const handleWebSocketMessage = (msg: any) => {
  if (msg.type === 'connected') {
    wsConnected.value = true
    refreshSessions()
  } else if (msg.type === 'message') {
    if (msg.sender_type === 'user' && currentSession.value?.id === msg.session_id) {
      const newMessage: SupportMessage = {
        id: msg.id || Date.now(),
        session_id: msg.session_id,
        sender_type: msg.sender_type,
        sender_id: msg.sender_id,
        content: msg.content,
        is_read: msg.is_read || false,
        created_at: msg.created_at || new Date().toISOString()
      }
      messages.value.push(newMessage)
      scrollToBottom()
    }
    refreshSessions()
  } else if (msg.type === 'session_update') {
    refreshSessions()
  } else if (msg.type === 'typing') {
    if (msg.is_typing && currentSession.value?.id === msg.session_id) {
      isTyping.value = true
      typingUserType.value = 'user'
      scrollToBottom()
    } else {
      isTyping.value = false
    }
  }
}

const selectSession = async (session: SupportSession) => {
  currentSession.value = session
  await loadMessages()
}

const assignSession = async () => {
  if (!currentSession.value) return
  
  try {
    const res = await assignSupportSession(currentSession.value.id)
    currentSession.value = res
    ElMessage.success('已接入会话')
    refreshSessions()
  } catch (error) {
    console.error('接入会话失败:', error)
    ElMessage.error('接入会话失败')
  }
}

const closeSession = async () => {
  if (!currentSession.value) return
  
  try {
    await ElMessageBox.confirm('确定要结束当前会话吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await closeAdminSupportSession(currentSession.value.id)
    currentSession.value.status = 'closed'
    ElMessage.success('会话已结束')
    refreshSessions()
  } catch {
    // 用户取消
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
  
  adminSupportWs.sendTyping(currentSession.value.id, true)
  
  typingTimer.value = setTimeout(() => {
    adminSupportWs.sendTyping(currentSession.value.id, false)
  }, 2000)
}

const handleSend = () => {
  const content = messageInput.value.trim()
  if (!content || !currentSession.value) return
  
  if (currentSession.value.status === 'pending') {
    ElMessage.warning('请先接入会话')
    return
  }
  
  const newMessage: SupportMessage = {
    id: Date.now(),
    session_id: currentSession.value.id,
    sender_type: 'admin',
    sender_id: userStore.userId,
    content: content,
    is_read: false,
    created_at: new Date().toISOString()
  }
  
  messages.value.push(newMessage)
  messageInput.value = ''
  scrollToBottom()
  
  adminSupportWs.sendMessage(currentSession.value.id, content)
  
  if (typingTimer.value) {
    clearTimeout(typingTimer.value)
    typingTimer.value = null
  }
  adminSupportWs.sendTyping(currentSession.value.id, false)
}

const handleTabChange = () => {
  currentSession.value = null
  messages.value = []
}

const getStatusTagType = (status: string) => {
  switch (status) {
    case 'pending': return 'warning'
    case 'active': return 'primary'
    case 'closed': return 'info'
    default: return 'info'
  }
}

const getStatusText = (status: string) => {
  switch (status) {
    case 'pending': return '待接入'
    case 'active': return '处理中'
    case 'closed': return '已关闭'
    default: return status
  }
}

const formatTime = (time: string) => {
  if (!time) return ''
  const date = new Date(time)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(() => {
  refreshSessions()
  connectWebSocket()
})

onUnmounted(() => {
  adminSupportWs.disconnect()
  if (typingTimer.value) {
    clearTimeout(typingTimer.value)
  }
})
</script>

<style scoped lang="css">
.support-management-page {
  height: calc(100vh - 120px);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.header-card {
  flex-shrink: 0;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-left h2 {
  margin: 0;
  font-size: 18px;
  color: #303133;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 16px;
  font-size: 13px;
}

.connection-status.connected {
  background: #f0f9eb;
  color: #67c23a;
}

.connection-status.disconnected {
  background: #fef0f0;
  color: #f56c6c;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #f56c6c;
}

.connection-status.connected .status-dot {
  background: #67c23a;
}

.content-container {
  flex: 1;
  display: flex;
  gap: 20px;
  min-height: 0;
}

.sessions-panel {
  width: 380px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  overflow: hidden;
}

.sessions-panel :deep(.el-tabs__header) {
  margin: 0;
  padding: 0 16px;
}

.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
}

.session-item {
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: 8px;
  border: 1px solid transparent;
}

.session-item:hover {
  background: #f5f7fa;
}

.session-item.active {
  background: #ecf5ff;
  border-color: #409eff;
}

.session-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-text {
  display: flex;
  flex-direction: column;
}

.user-name {
  font-weight: 600;
  color: #303133;
  font-size: 14px;
}

.user-id {
  font-size: 12px;
  color: #909399;
}

.session-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}

.session-time {
  font-size: 12px;
  color: #909399;
}

.session-preview {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-left: 46px;
}

.preview-text {
  color: #606266;
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.unread-badge {
  margin-left: 8px;
}

.chat-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  overflow: hidden;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #e4e7ed;
  flex-shrink: 0;
}

.chat-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.chat-text {
  display: flex;
  flex-direction: column;
}

.chat-text h3 {
  margin: 0;
  font-size: 16px;
  color: #303133;
}

.user-id-small {
  font-size: 12px;
  color: #909399;
  font-weight: normal;
}

.session-status {
  font-size: 13px;
  color: #606266;
  margin-top: 4px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f5f7fa;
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
  color: #303133;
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
  color: #909399;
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
  color: #909399;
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
  border-top: 1px solid #e4e7ed;
  display: flex;
  gap: 12px;
  flex-shrink: 0;
}

.message-input {
  flex: 1;
  min-height: 44px;
  max-height: 120px;
  padding: 10px 16px;
  border: 1px solid #dcdfe6;
  border-radius: 22px;
  font-size: 14px;
  resize: none;
  outline: none;
  line-height: 1.5;
}

.message-input:focus {
  border-color: #409eff;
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

.chat-closed-notice {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  color: #909399;
}

.chat-closed-notice p {
  margin: 12px 0 0 0;
  font-size: 14px;
}
</style>
