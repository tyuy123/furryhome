<template>
  <div class="messages-page">
    <el-card class="search-card">
      <div class="card-header">
        <span>私信管理</span>
        <div class="header-actions">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索用户ID"
            style="width: 180px; margin-right: 10px;"
            clearable
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="fetchConversations" style="margin-left: 10px;">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card class="list-card">
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="会话列表" name="conversations">
          <el-table
            v-loading="loading"
            :data="conversationList"
            style="width: 100%"
          >
            <el-table-column prop="id" label="会话ID" width="80" />
            <el-table-column label="用户1" min-width="150">
              <template #default="{ row }">
                <div class="user-cell">
                  <el-avatar :size="32" :src="row.user1_avatar ? getImageUrl(row.user1_avatar) : ''">
                    {{ (row.user1_nickname || 'U')[0].toUpperCase() }}
                  </el-avatar>
                  <span class="user-name">
                    {{ row.user1_nickname || '用户' }}
                    <span class="user-id">(ID: {{ row.user1_id }})</span>
                  </span>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="用户2" min-width="150">
              <template #default="{ row }">
                <div class="user-cell">
                  <el-avatar :size="32" :src="row.user2_avatar ? getImageUrl(row.user2_avatar) : ''">
                    {{ (row.user2_nickname || 'U')[0].toUpperCase() }}
                  </el-avatar>
                  <span class="user-name">
                    {{ row.user2_nickname || '用户' }}
                    <span class="user-id">(ID: {{ row.user2_id }})</span>
                  </span>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="最后消息" min-width="200">
              <template #default="{ row }">
                <span class="last-message">{{ row.last_message || '暂无消息' }}</span>
              </template>
            </el-table-column>
            <el-table-column label="最后消息时间" width="170">
              <template #default="{ row }">
                {{ formatTime(row.last_message_at) }}
              </template>
            </el-table-column>
            <el-table-column label="创建时间" width="170">
              <template #default="{ row }">
                {{ formatTime(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link @click="viewConversation(row)">
                  查看消息
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          
          <div class="pagination-wrapper">
            <el-pagination
              v-model:current-page="pagination.page"
              v-model:page-size="pagination.pageSize"
              :page-sizes="[10, 20, 50, 100]"
              :total="pagination.total"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
            />
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="消息详情" name="messages">
          <template v-if="currentConversation">
            <div class="conversation-info">
              <div class="conversation-users">
                <span>
                  会话 <strong>#{{ currentConversation.id }}</strong>:
                  {{ currentConversation.user1_nickname || '用户' }} (ID: {{ currentConversation.user1_id }})
                  ↔
                  {{ currentConversation.user2_nickname || '用户' }} (ID: {{ currentConversation.user2_id }})
                </span>
                <el-button type="primary" link @click="activeTab = 'conversations'">
                  返回会话列表
                </el-button>
              </div>
            </div>
            
            <div class="messages-list">
              <div 
                v-for="msg in messageList" 
                :key="msg.id"
                class="message-item"
                :class="{ 'message-other': msg.sender_id === currentConversation.user2_id }"
              >
                <div class="message-avatar">
                  <el-avatar 
                    :size="36" 
                    :src="(msg.sender_id === currentConversation.user1_id ? currentConversation.user1_avatar : currentConversation.user2_avatar) ? getImageUrl(msg.sender_id === currentConversation.user1_id ? currentConversation.user1_avatar : currentConversation.user2_avatar) : ''"
                  >
                    {{ ((msg.sender_id === currentConversation.user1_id ? currentConversation.user1_nickname : currentConversation.user2_nickname) || 'U')[0].toUpperCase() }}
                  </el-avatar>
                </div>
                <div class="message-content">
                  <div class="message-header">
                    <span class="message-sender">
                      {{ (msg.sender_id === currentConversation.user1_id ? currentConversation.user1_nickname : currentConversation.user2_nickname) || '用户' }}
                      <span class="sender-id">(ID: {{ msg.sender_id }})</span>
                    </span>
                    <span class="message-time">{{ formatTime(msg.created_at) }}</span>
                  </div>
                  <div class="message-bubble">
                    {{ msg.content }}
                  </div>
                  <div class="message-footer">
                    <el-tag v-if="msg.is_read" type="success" size="small">已读</el-tag>
                    <el-tag v-else type="warning" size="small">未读</el-tag>
                  </div>
                </div>
              </div>
              
              <el-empty v-if="messageList.length === 0 && !messagesLoading" description="该会话暂无消息" />
              
              <div v-if="messagesLoading" class="loading-messages">
                <el-icon class="is-loading"><Loading /></el-icon>
              </div>
            </div>
            
            <div class="pagination-wrapper">
              <el-pagination
                v-model:current-page="messagePagination.page"
                v-model:page-size="messagePagination.pageSize"
                :page-sizes="[20, 50, 100]"
                :total="messagePagination.total"
                layout="total, sizes, prev, pager, next, jumper"
                @size-change="handleMessageSizeChange"
                @current-change="handleMessageCurrentChange"
              />
            </div>
          </template>
          
          <el-empty v-else description="请先选择一个会话查看消息详情" />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh, Loading } from '@element-plus/icons-vue'
import { getConversations, getMessages } from '@/api/message'
import { getImageUrl } from '@/utils'

const loading = ref(false)
const messagesLoading = ref(false)
const activeTab = ref('conversations')
const searchKeyword = ref('')
const currentConversation = ref<any>(null)

const conversationList = ref<any[]>([])
const messageList = ref<any[]>([])

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const messagePagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const formatTime = (time: string | null) => {
  if (!time) return '-'
  const date = new Date(time)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

const fetchConversations = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize
    }
    
    if (searchKeyword.value && !isNaN(Number(searchKeyword.value))) {
      params.user_id = Number(searchKeyword.value)
    }
    
    const res = await getConversations(params)
    conversationList.value = res.data || []
    pagination.total = res.total || 0
  } catch (error) {
    console.error('Failed to fetch conversations:', error)
    ElMessage.error('获取会话列表失败')
  } finally {
    loading.value = false
  }
}

const fetchMessages = async () => {
  if (!currentConversation.value) return
  
  messagesLoading.value = true
  try {
    const res = await getMessages({
      skip: (messagePagination.page - 1) * messagePagination.pageSize,
      limit: messagePagination.pageSize,
      conversation_id: currentConversation.value.id
    })
    messageList.value = res.data || []
    messageList.value.reverse()
    messagePagination.total = res.total || 0
  } catch (error) {
    console.error('Failed to fetch messages:', error)
    ElMessage.error('获取消息列表失败')
  } finally {
    messagesLoading.value = false
  }
}

const viewConversation = (row: any) => {
  currentConversation.value = row
  messagePagination.page = 1
  activeTab.value = 'messages'
  fetchMessages()
}

const handleSearch = () => {
  pagination.page = 1
  fetchConversations()
}

const handleTabChange = (tab: string) => {
  if (tab === 'messages' && currentConversation.value) {
    fetchMessages()
  }
}

const handleSizeChange = (size: number) => {
  pagination.pageSize = size
  pagination.page = 1
  fetchConversations()
}

const handleCurrentChange = (page: number) => {
  pagination.page = page
  fetchConversations()
}

const handleMessageSizeChange = (size: number) => {
  messagePagination.pageSize = size
  messagePagination.page = 1
  fetchMessages()
}

const handleMessageCurrentChange = (page: number) => {
  messagePagination.page = page
  fetchMessages()
}

fetchConversations()
</script>

<style scoped lang="css">
.messages-page {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 16px;
}

.header-actions {
  display: flex;
  align-items: center;
}

.search-card {
  margin-bottom: 20px;
}

.list-card {
  min-height: 500px;
}

.user-cell {
  display: flex;
  align-items: center;
}

.user-name {
  margin-left: 10px;
  display: flex;
  flex-direction: column;
}

.user-id {
  font-size: 12px;
  color: #909399;
}

.last-message {
  display: block;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #606266;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}

.conversation-info {
  margin-bottom: 20px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.conversation-users {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #606266;
}

.conversation-users strong {
  color: #303133;
}

.messages-list {
  min-height: 400px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.message-item {
  display: flex;
  margin-bottom: 20px;
}

.message-item.message-other {
  flex-direction: row-reverse;
}

.message-item.message-other .message-content {
  text-align: right;
}

.message-avatar {
  flex-shrink: 0;
}

.message-content {
  max-width: 70%;
  margin: 0 12px;
}

.message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.message-sender {
  font-weight: 600;
  color: #303133;
}

.sender-id {
  font-weight: 400;
  font-size: 12px;
  color: #909399;
}

.message-time {
  font-size: 12px;
  color: #909399;
}

.message-bubble {
  display: inline-block;
  padding: 12px 16px;
  background: white;
  border-radius: 8px;
  line-height: 1.6;
  word-break: break-word;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.message-item.message-other .message-bubble {
  background: #e6f4ff;
}

.message-footer {
  margin-top: 6px;
}

.loading-messages {
  display: flex;
  justify-content: center;
  padding: 20px;
}

.loading-messages .el-icon {
  font-size: 24px;
  color: #409eff;
}
</style>
