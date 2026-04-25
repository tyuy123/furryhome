<template>
  <div class="pet-comments-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>宠物评论管理</span>
          <div class="header-actions">
            <el-select
              v-model="filterPetId"
              placeholder="按宠物筛选"
              style="width: 200px; margin-right: 10px;"
              clearable
              @change="handleFilter"
            >
              <el-option
                v-for="pet in petList"
                :key="pet.id"
                :label="pet.name"
                :value="pet.id"
              />
            </el-select>
          </div>
        </div>
      </template>

      <el-table :data="commentList" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="评论内容" min-width="200">
          <template #default="{ row }">
            <div class="comment-content">
              <div class="content-text">{{ row.content }}</div>
              <div v-if="row.parent_id" class="reply-tag">
                回复
                <span v-if="row.reply_to_user" class="reply-user">
                  {{ row.reply_to_user.nickname || row.reply_to_user.username }}
                </span>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="宠物信息" width="180">
          <template #default="{ row }">
            <div v-if="row.pet" class="pet-info">
              <el-image
                :src="row.pet.image_url"
                fit="cover"
                style="width: 40px; height: 40px; border-radius: 6px;"
              />
              <span class="pet-name">{{ row.pet.name }}</span>
            </div>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="评论用户" width="150">
          <template #default="{ row }">
            <div v-if="row.user" class="user-info">
              <el-avatar :size="32" :src="row.user.avatar_url">
                {{ (row.user.nickname || row.user.username).charAt(0).toUpperCase() }}
              </el-avatar>
              <span class="user-name">{{ row.user.nickname || row.user.username }}</span>
            </div>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="喜欢" width="70">
          <template #default="{ row }">
            <span class="like-count">❤️ {{ row.likes_count }}</span>
          </template>
        </el-table-column>
        <el-table-column label="讨厌" width="70">
          <template #default="{ row }">
            <span class="dislike-count">💔 {{ row.dislikes_count }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="100">
          <template #default="{ row }">
            <el-button type="danger" link @click="handleDelete(row)">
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
import { pet, type Pet, type PetComment } from '@/api'

const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const filterPetId = ref<number | undefined>()
const petList = ref<Pet[]>([])
const commentList = ref<PetComment[]>([])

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

const fetchPetList = async () => {
  try {
    const data = await pet.getPetList({ limit: 1000 })
    petList.value = data || []
  } catch (error) {
    console.error('获取宠物列表失败:', error)
  }
}

const fetchCommentList = async () => {
  loading.value = true
  try {
    const data = await pet.getPetCommentList({
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value,
      pet_id: filterPetId.value
    })
    commentList.value = data || []
    total.value = (data as any)?.total ?? data?.length ?? 0
  } catch (error) {
    console.error('获取评论列表失败:', error)
    ElMessage.error('获取评论列表失败')
    commentList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  currentPage.value = 1
  fetchCommentList()
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  fetchCommentList()
}

const handleCurrentChange = (page: number) => {
  currentPage.value = page
  fetchCommentList()
}

const handleDelete = async (row: PetComment) => {
  try {
    await ElMessageBox.confirm('确定要删除该评论吗？此操作不可恢复！', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    })
    
    await pet.deletePetComment(row.id)
    ElMessage.success('删除成功')
    fetchCommentList()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除评论失败:', error)
      ElMessage.error('删除评论失败')
    }
  }
}

onMounted(() => {
  fetchPetList()
  fetchCommentList()
})
</script>

<style scoped lang="css">
.pet-comments-page {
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

.comment-content {
  word-break: break-all;
}

.content-text {
  color: #303133;
  line-height: 1.5;
}

.reply-tag {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.reply-user {
  color: #409eff;
  margin-left: 4px;
}

.pet-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.pet-name {
  color: #303133;
  font-size: 14px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-name {
  color: #303133;
  font-size: 14px;
}

.like-count,
.dislike-count {
  color: #606266;
  font-size: 13px;
}
</style>
