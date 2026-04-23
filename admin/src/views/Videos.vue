<template>
  <div class="videos-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>视频审核管理</span>
          <div class="header-actions">
            <el-select
              v-model="filterStatus"
              placeholder="审核状态"
              style="width: 150px; margin-right: 10px;"
              clearable
              @change="handleFilter"
            >
              <el-option value="pending" label="待审核" />
              <el-option value="approved" label="已通过" />
              <el-option value="rejected" label="已拒绝" />
            </el-select>
          </div>
        </div>
      </template>

      <el-table :data="videoList" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="video_url" label="预览" width="120">
          <template #default="{ row }">
            <div class="video-preview" @click="openPreview(row)">
              <div class="thumbnail-placeholder">
                <span class="play-icon">▶️</span>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="标题" min-width="180" show-overflow-tooltip />
        <el-table-column prop="user" label="上传者" width="120">
          <template #default="{ row }">
            <span>{{ row.user?.nickname || row.user?.username || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="views_count" label="浏览" width="80" />
        <el-table-column prop="likes_count" label="点赞" width="80" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="上传时间" width="160">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button 
              v-if="row.status === 'pending'" 
              type="success" 
              link 
              @click="handleApprove(row)"
            >
              通过
            </el-button>
            <el-button 
              v-if="row.status === 'pending'" 
              type="warning" 
              link 
              @click="handleReject(row)"
            >
              拒绝
            </el-button>
            <el-button 
              type="primary" 
              link 
              @click="openPreview(row)"
            >
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        style="margin-top: 20px; text-align: right;"
      />
    </el-card>

    <el-dialog
      v-model="previewVisible"
      title="视频详情"
      width="700px"
    >
      <div v-if="selectedVideo" class="preview-content">
        <div class="preview-video">
          <video 
            :src="getVideoUrl(selectedVideo.video_url)" 
            controls 
            style="width: 100%; border-radius: 8px;"
          >
            您的浏览器不支持视频播放。
          </video>
        </div>
        
        <div class="preview-info">
          <h3 class="preview-title">{{ selectedVideo.title }}</h3>
          
          <div class="preview-meta">
            <div class="meta-item">
              <span class="meta-label">上传者：</span>
              <span class="meta-value">
                {{ selectedVideo.user?.nickname || selectedVideo.user?.username || '-' }}
              </span>
            </div>
            <div class="meta-item">
              <span class="meta-label">状态：</span>
              <el-tag :type="getStatusType(selectedVideo.status)" size="small">
                {{ getStatusText(selectedVideo.status) }}
              </el-tag>
            </div>
            <div class="meta-item">
              <span class="meta-label">上传时间：</span>
              <span class="meta-value">{{ formatDate(selectedVideo.created_at) }}</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">浏览：</span>
              <span class="meta-value">{{ selectedVideo.views_count }}</span>
              <span style="margin-left: 20px;" class="meta-label">点赞：</span>
              <span class="meta-value">{{ selectedVideo.likes_count }}</span>
            </div>
          </div>
          
          <div v-if="selectedVideo.description" class="preview-description">
            <div class="meta-label" style="margin-bottom: 8px;">描述：</div>
            <p>{{ selectedVideo.description }}</p>
          </div>
          
          <div v-if="selectedVideo.status === 'rejected' && selectedVideo.review_comment" class="review-comment">
            <div class="meta-label" style="margin-bottom: 8px;">审核评语：</div>
            <p class="reject-comment">{{ selectedVideo.review_comment }}</p>
          </div>
        </div>
        
        <div v-if="selectedVideo.status === 'pending'" class="preview-actions">
          <el-form label-position="top">
            <el-form-item label="审核评语（可选）">
              <el-input
                v-model="reviewComment"
                type="textarea"
                :rows="2"
                placeholder="请输入审核评语..."
              />
            </el-form-item>
          </el-form>
          
          <div class="action-buttons">
            <el-button type="success" :loading="actionLoading" @click="confirmApprove">
              审核通过
            </el-button>
            <el-button type="warning" :loading="actionLoading" @click="confirmReject">
              审核拒绝
            </el-button>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { video } from '@/api'
import type { Video } from '@/api/video'

const loading = ref(false)
const actionLoading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const filterStatus = ref<string | undefined>()
const previewVisible = ref(false)
const selectedVideo = ref<Video | null>(null)
const reviewComment = ref('')

const videoList = ref<Video[]>([])

const formatDate = (dateStr: string | null | undefined) => {
  if (!dateStr) return '-'
  
  let date: Date
  
  if (typeof dateStr === 'string') {
    const parsed = new Date(dateStr)
    if (!isNaN(parsed.getTime())) {
      date = parsed
    } else {
      const formattedStr = dateStr.replace(' ', 'T')
      date = new Date(formattedStr)
    }
  } else {
    date = new Date(dateStr)
  }
  
  if (isNaN(date.getTime())) {
    return '-'
  }
  
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getStatusType = (status: string) => {
  const typeMap: Record<string, string> = {
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status: string) => {
  const textMap: Record<string, string> = {
    'pending': '待审核',
    'approved': '已通过',
    'rejected': '已拒绝'
  }
  return textMap[status] || status
}

const getVideoUrl = (url: string) => {
  if (url.startsWith('http')) {
    return url
  }
  return url
}

const fetchVideoList = async () => {
  loading.value = true
  try {
    const data = await video.getVideoList({
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value,
      status: filterStatus.value
    })
    videoList.value = (data as unknown as Video[]) || []
    total.value = videoList.value.length
  } catch (error) {
    console.error('获取视频列表失败:', error)
    ElMessage.error('获取视频列表失败')
    videoList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  currentPage.value = 1
  fetchVideoList()
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  fetchVideoList()
}

const handleCurrentChange = (page: number) => {
  currentPage.value = page
  fetchVideoList()
}

const openPreview = (video: Video) => {
  selectedVideo.value = video
  reviewComment.value = ''
  previewVisible.value = true
}

const handleApprove = (video: Video) => {
  selectedVideo.value = video
  reviewComment.value = ''
  previewVisible.value = true
}

const handleReject = (video: Video) => {
  selectedVideo.value = video
  reviewComment.value = ''
  previewVisible.value = true
}

const confirmApprove = async () => {
  if (!selectedVideo.value) return
  
  actionLoading.value = true
  try {
    await video.approveVideo(selectedVideo.value.id, {
      review_comment: reviewComment.value || undefined
    })
    ElMessage.success('审核通过成功')
    previewVisible.value = false
    fetchVideoList()
  } catch (error) {
    console.error('审核通过失败:', error)
    ElMessage.error('审核通过失败')
  } finally {
    actionLoading.value = false
  }
}

const confirmReject = async () => {
  if (!selectedVideo.value) return
  
  actionLoading.value = true
  try {
    await video.rejectVideo(selectedVideo.value.id, {
      review_comment: reviewComment.value || undefined
    })
    ElMessage.success('审核拒绝成功')
    previewVisible.value = false
    fetchVideoList()
  } catch (error) {
    console.error('审核拒绝失败:', error)
    ElMessage.error('审核拒绝失败')
  } finally {
    actionLoading.value = false
  }
}

onMounted(() => {
  fetchVideoList()
})
</script>

<style scoped lang="css">
.videos-page {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  align-items: center;
}

.video-preview {
  width: 80px;
  height: 50px;
  background-color: #f5f7fa;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}

.video-preview:hover {
  background-color: #e4e7ed;
}

.thumbnail-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
}

.play-icon {
  font-size: 1.2rem;
}

.preview-content {
  padding: 10px 0;
}

.preview-video {
  margin-bottom: 20px;
  background-color: #000;
  border-radius: 8px;
  overflow: hidden;
}

.preview-title {
  font-size: 1.2rem;
  font-weight: bold;
  color: #303133;
  margin: 0 0 15px 0;
}

.preview-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
  margin-bottom: 20px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
}

.meta-label {
  color: #909399;
  font-size: 0.9rem;
}

.meta-value {
  color: #303133;
  font-size: 0.9rem;
}

.preview-description {
  padding: 12px;
  background-color: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 15px;
}

.preview-description p {
  margin: 0;
  color: #606266;
  line-height: 1.6;
}

.review-comment {
  padding: 12px;
  background-color: #fef0f0;
  border-radius: 8px;
  border-left: 4px solid #f56c6c;
}

.reject-comment {
  margin: 0;
  color: #606266;
}

.preview-actions {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  margin-top: 15px;
}
</style>
