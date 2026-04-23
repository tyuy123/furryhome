<template>
  <div class="pets-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>宠物管理</span>
          <div class="header-actions">
            <el-select
              v-model="filterFeatured"
              placeholder="是否精选"
              style="width: 120px; margin-right: 10px;"
              clearable
              @change="handleFilter"
            >
              <el-option :value="1" label="已精选" />
              <el-option :value="0" label="未精选" />
            </el-select>
          </div>
        </div>
      </template>

      <el-table :data="petList" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="image_url" label="图片" width="100">
          <template #default="{ row }">
            <el-image
              :src="row.image_url"
              :preview-src-list="[row.image_url]"
              fit="cover"
              style="width: 60px; height: 60px; border-radius: 8px;"
            />
          </template>
        </el-table-column>
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="description" label="描述" show-overflow-tooltip />
        <el-table-column prop="likes_count" label="点赞" width="80" />
        <el-table-column prop="comments_count" label="评论" width="80" />
        <el-table-column label="是否精选" width="100">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_featured"
              :active-value="1"
              :inactive-value="0"
              @change="handleToggleFeatured(row)"
            />
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="150">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">
              编辑
            </el-button>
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

    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="80px"
      >
        <el-form-item label="名称" prop="name">
          <el-input v-model="formData.name" placeholder="请输入宠物名称" />
        </el-form-item>
        <el-form-item label="图片URL" prop="image_url">
          <el-input v-model="formData.image_url" placeholder="请输入图片URL" />
        </el-form-item>
        <el-form-item label="图片预览">
          <el-image
            v-if="formData.image_url"
            :src="formData.image_url"
            fit="cover"
            style="width: 150px; height: 150px; border-radius: 8px;"
          />
          <span v-else class="image-placeholder">请输入图片URL预览</span>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { pet } from '@/api'
import { Plus } from '@element-plus/icons-vue'

const loading = ref(false)
const submitLoading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const filterFeatured = ref<number | undefined>()
const dialogVisible = ref(false)
const dialogTitle = ref('编辑宠物')

const petList = ref<any[]>([])

const formData = reactive({
  id: 0,
  name: '',
  image_url: '',
  description: ''
})

const formRules: FormRules = {
  name: [
    { required: true, message: '名称不能为空', trigger: 'blur' },
    { min: 1, max: 100, message: '名称长度在1到100个字符之间', trigger: 'blur' }
  ],
  image_url: [
    { required: true, message: '图片URL不能为空', trigger: 'blur' }
  ]
}

const formRef = ref<FormInstance>()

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
  loading.value = true
  try {
    const data = await pet.getPetList({
      page: currentPage.value,
      limit: pageSize.value,
      is_featured: filterFeatured.value
    })
    petList.value = data || []
    total.value = (data as any)?.total ?? data?.length ?? 0
  } catch (error) {
    console.error('获取宠物列表失败:', error)
    ElMessage.error('获取宠物列表失败')
    petList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  currentPage.value = 1
  fetchPetList()
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  fetchPetList()
}

const handleCurrentChange = (page: number) => {
  currentPage.value = page
  fetchPetList()
}

const handleEdit = (row: any) => {
  dialogTitle.value = '编辑宠物'
  formData.id = row.id
  formData.name = row.name
  formData.image_url = row.image_url
  formData.description = row.description || ''
  dialogVisible.value = true
}

const handleToggleFeatured = async (row: any) => {
  const originalValue = row.is_featured === 1 ? 1 : 0
  
  try {
    const result = await pet.toggleFeatured(row.id)
    ElMessage.success(result.message || (row.is_featured ? '已设为精选' : '已取消精选'))
  } catch (error) {
    row.is_featured = originalValue
    console.error('更新精选状态失败:', error)
    ElMessage.error('更新精选状态失败')
  }
}

const handleDelete = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要删除该宠物吗？此操作不可恢复！', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    })
    
    await pet.deletePet(row.id)
    ElMessage.success('删除成功')
    fetchPetList()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除宠物失败:', error)
      ElMessage.error('删除宠物失败')
    }
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await pet.updatePet(formData.id, {
          name: formData.name,
          image_url: formData.image_url,
          description: formData.description
        })
        
        ElMessage.success('编辑成功')
        dialogVisible.value = false
        fetchPetList()
      } catch (error) {
        console.error('提交失败:', error)
        ElMessage.error('提交失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

onMounted(() => {
  fetchPetList()
})
</script>

<style scoped lang="css">
.pets-page {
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

.image-placeholder {
  display: inline-block;
  width: 150px;
  height: 150px;
  background-color: #f5f7fa;
  border-radius: 8px;
  display: flex;
  justify-content: center;
  align-items: center;
  color: #909399;
  font-size: 14px;
}
</style>
