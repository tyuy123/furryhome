<template>
  <div class="reviews-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>商品评价管理</span>
          <div class="header-actions">
            <el-select
              v-model="filterRating"
              placeholder="按评分筛选"
              style="width: 120px; margin-right: 10px;"
              clearable
              @change="handleSearch"
            >
              <el-option :value="1" label="1星" />
              <el-option :value="2" label="2星" />
              <el-option :value="3" label="3星" />
              <el-option :value="4" label="4星" />
              <el-option :value="5" label="5星" />
            </el-select>
            <el-select
              v-model="filterVisible"
              placeholder="按状态筛选"
              style="width: 120px; margin-right: 10px;"
              clearable
              @change="handleSearch"
            >
              <el-option :value="true" label="已显示" />
              <el-option :value="false" label="已隐藏" />
            </el-select>
            <el-select
              v-model="filterDeleted"
              placeholder="是否已删除"
              style="width: 120px; margin-right: 10px;"
              @change="handleSearch"
            >
              <el-option :value="false" label="正常" />
              <el-option :value="true" label="已删除" />
            </el-select>
          </div>
        </div>
      </template>

      <el-form :inline="true" :model="filterForm" class="filter-form">
        <el-form-item label="商品ID">
          <el-input-number
            v-model="filterForm.product_id"
            :min="1"
            placeholder="商品ID"
            style="width: 120px;"
            @change="handleSearch"
          />
        </el-form-item>
        <el-form-item label="用户">
          <el-input
            v-model="filterForm.user_name"
            placeholder="用户名/昵称"
            clearable
            @keyup.enter="handleSearch"
            style="width: 150px;"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="reviewList" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="评分" width="120">
          <template #default="{ row }">
            <div class="rating-stars">
              <span 
                v-for="star in 5" 
                :key="star"
                class="star"
                :class="{ active: star <= row.rating }"
              >
                ★
              </span>
              <span class="rating-text">({{ row.rating }}星)</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="评价内容" min-width="250">
          <template #default="{ row }">
            <div class="review-content">
              <div class="content-text">{{ row.content || '（无内容）' }}</div>
              <div v-if="row.images && row.images.length > 0" class="review-images">
                <el-image
                  v-for="(img, idx) in row.images.slice(0, 3)"
                  :key="idx"
                  :src="img"
                  fit="cover"
                  style="width: 40px; height: 40px; margin-right: 4px; border-radius: 4px;"
                  :preview-src-list="row.images"
                />
                <span v-if="row.images.length > 3" class="more-images">
                  +{{ row.images.length - 3 }}
                </span>
              </div>
              
              <div v-if="row.has_follow" class="follow-review">
                <div class="follow-header">
                  <el-tag type="primary" size="small">追评</el-tag>
                  <span class="follow-date">{{ formatDate(row.follow_created_at) }}</span>
                </div>
                <div class="follow-content" v-if="row.follow_content">
                  <div class="follow-text">{{ row.follow_content }}</div>
                </div>
                <div v-if="row.follow_images && row.follow_images.length > 0" class="follow-images">
                  <el-image
                    v-for="(img, idx) in row.follow_images.slice(0, 3)"
                    :key="idx"
                    :src="img"
                    fit="cover"
                    style="width: 36px; height: 36px; margin-right: 4px; border-radius: 4px;"
                    :preview-src-list="row.follow_images"
                  />
                  <span v-if="row.follow_images.length > 3" class="more-images">
                    +{{ row.follow_images.length - 3 }}
                  </span>
                </div>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="商品信息" width="180">
          <template #default="{ row }">
            <div class="product-info">
              <el-avatar
                :size="40"
                :src="row.product_image"
                shape="square"
              />
              <div class="product-detail">
                <div class="product-name">{{ row.product_name || '-' }}</div>
                <div class="product-id">ID: {{ row.product_id }}</div>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="评价用户" width="150">
          <template #default="{ row }">
            <div class="user-info">
              <el-avatar :size="32" :src="row.user_avatar">
                {{ (row.user_name || '匿').charAt(0) }}
              </el-avatar>
              <span class="user-name">
                {{ row.is_anonymous ? '匿名用户' : (row.user_name || '-') }}
              </span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <div class="status-badges">
              <el-tag v-if="row.is_deleted" type="danger" size="small">已删除</el-tag>
              <el-tag v-else :type="row.is_visible ? 'success' : 'warning'" size="small">
                {{ row.is_visible ? '已显示' : '已隐藏' }}
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="180">
          <template #default="{ row }">
            <el-button 
              v-if="!row.is_deleted"
              :type="row.is_visible ? 'warning' : 'primary'"
              link 
              @click="handleToggleVisible(row)"
            >
              {{ row.is_visible ? '隐藏' : '显示' }}
            </el-button>
            <el-button 
              v-if="row.is_deleted"
              type="primary"
              link 
              @click="handleRestore(row)"
            >
              恢复
            </el-button>
            <el-button 
              v-if="!row.is_deleted"
              type="danger" 
              link 
              @click="handleDelete(row)"
            >
              删除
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
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { review, type ProductReview } from '@/api'

const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const filterRating = ref<number | undefined>()
const filterVisible = ref<boolean | undefined>()
const filterDeleted = ref(false)

const filterForm = reactive({
  product_id: undefined as number | undefined,
  user_name: ''
})

const reviewList = ref<ProductReview[]>([])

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

const fetchReviewList = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    }
    
    if (filterForm.product_id !== undefined) {
      params.product_id = filterForm.product_id
    }
    if (filterForm.user_name) {
      params.user_name = filterForm.user_name
    }
    if (filterRating.value !== undefined) {
      params.rating = filterRating.value
    }
    if (filterVisible.value !== undefined) {
      params.is_visible = filterVisible.value
    }
    params.is_deleted = filterDeleted.value
    
    const data = await review.getReviewList(params)
    reviewList.value = data || []
    total.value = (data as any)?.total ?? data?.length ?? 0
  } catch (error) {
    console.error('获取评价列表失败:', error)
    ElMessage.error('获取评价列表失败')
    reviewList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  fetchReviewList()
}

const handleReset = () => {
  filterForm.product_id = undefined
  filterForm.user_name = ''
  filterRating.value = undefined
  filterVisible.value = undefined
  filterDeleted.value = false
  currentPage.value = 1
  fetchReviewList()
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  fetchReviewList()
}

const handleCurrentChange = (page: number) => {
  currentPage.value = page
  fetchReviewList()
}

const handleToggleVisible = async (row: ProductReview) => {
  try {
    const actionText = row.is_visible ? '隐藏' : '显示'
    await ElMessageBox.confirm(`确定要${actionText}该评价吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await review.toggleReviewVisible(row.id)
    ElMessage.success(`${actionText}成功`)
    fetchReviewList()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('操作失败:', error)
      ElMessage.error('操作失败')
    }
  }
}

const handleDelete = async (row: ProductReview) => {
  try {
    await ElMessageBox.confirm('确定要删除该评价吗？此操作不可恢复！', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    })
    
    await review.deleteReview(row.id)
    ElMessage.success('删除成功')
    fetchReviewList()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除评价失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

const handleRestore = async (row: ProductReview) => {
  try {
    await ElMessageBox.confirm('确定要恢复该评价吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await review.restoreReview(row.id)
    ElMessage.success('恢复成功')
    fetchReviewList()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('恢复评价失败:', error)
      ElMessage.error('恢复失败')
    }
  }
}

onMounted(() => {
  fetchReviewList()
})
</script>

<style scoped lang="css">
.reviews-page {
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

.filter-form {
  margin-bottom: 20px;
}

.rating-stars {
  display: flex;
  align-items: center;
  gap: 2px;
}

.star {
  font-size: 14px;
  color: #e4e4e4;
}

.star.active {
  color: #ffd700;
}

.rating-text {
  margin-left: 4px;
  font-size: 12px;
  color: #909399;
}

.review-content {
  word-break: break-all;
}

.content-text {
  color: #303133;
  line-height: 1.5;
  max-height: 3em;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.review-images {
  margin-top: 8px;
  display: flex;
  align-items: center;
}

.more-images {
  font-size: 12px;
  color: #909399;
  margin-left: 4px;
}

.product-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.product-detail {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.product-name {
  color: #303133;
  font-size: 13px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 100px;
}

.product-id {
  color: #909399;
  font-size: 12px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-name {
  color: #303133;
  font-size: 13px;
}

.status-badges {
  display: flex;
  gap: 4px;
}

.follow-review {
  margin-top: 12px;
  padding: 10px;
  background: #f0f7ff;
  border-radius: 6px;
  border-left: 3px solid #409eff;
}

.follow-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.follow-date {
  font-size: 12px;
  color: #909399;
}

.follow-content {
  margin-bottom: 6px;
}

.follow-text {
  font-size: 13px;
  color: #606266;
  line-height: 1.5;
  max-height: 3em;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.follow-images {
  display: flex;
  align-items: center;
}
</style>
