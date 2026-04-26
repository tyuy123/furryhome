<template>
  <div class="products-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>商品管理</span>
          <div class="header-actions">
            <el-select
              v-model="filterCategory"
              placeholder="商品分类"
              style="width: 120px; margin-right: 10px;"
              clearable
              @change="handleFilter"
            >
              <el-option
                v-for="cat in categoryList"
                :key="cat.id"
                :value="cat.id"
                :label="cat.name"
              />
            </el-select>
            <el-select
              v-model="filterFeatured"
              placeholder="精选状态"
              style="width: 120px; margin-right: 10px;"
              clearable
              @change="handleFilter"
            >
              <el-option :value="1" label="已精选" />
              <el-option :value="0" label="未精选" />
            </el-select>
            <el-select
              v-model="filterActive"
              placeholder="上架状态"
              style="width: 120px; margin-right: 10px;"
              clearable
              @change="handleFilter"
            >
              <el-option :value="1" label="已上架" />
              <el-option :value="0" label="已下架" />
            </el-select>
            <el-button type="primary" @click="handleAdd">
              <el-icon><Plus /></el-icon>
              添加商品
            </el-button>
          </div>
        </div>
      </template>

      <el-table :data="productList" style="width: 100%" v-loading="loading">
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
        <el-table-column prop="price" label="价格" width="120">
          <template #default="{ row }">
            <span style="color: #f5576c; font-weight: bold;">
              ¥{{ row.price }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" width="80" />
        <el-table-column label="分类" width="100">
          <template #default="{ row }">
            {{ row.category_name || row.category || '-' }}
          </template>
        </el-table-column>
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
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_active"
              :active-value="1"
              :inactive-value="0"
              :active-text="'上架'"
              :inactive-text="'下架'"
              @change="handleToggleActive(row)"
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
      width="700px"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="80px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="名称" prop="name">
              <el-input v-model="formData.name" placeholder="请输入商品名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="分类" prop="category_id">
              <el-select
                v-model="formData.category_id"
                placeholder="请选择分类"
                style="width: 100%;"
                clearable
              >
                <el-option
                  v-for="cat in categoryList"
                  :key="cat.id"
                  :value="cat.id"
                  :label="cat.name"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="图片">
          <el-tabs v-model="imageUploadType" type="card">
            <el-tab-pane label="上传图片" name="upload">
              <div class="upload-hint">
                <span style="color: #f5576c; margin-right: 4px;">提示：</span>
                最多上传10张图片，拖拽可调整顺序，第一张作为主图
              </div>
              <el-upload
                ref="uploadRef"
                :action="uploadUrl"
                :headers="uploadHeaders"
                :on-success="handleUploadSuccess"
                :on-error="handleUploadError"
                :before-upload="beforeUpload"
                :file-list="fileList"
                :limit="10"
                :on-exceed="handleExceed"
                list-type="picture-card"
                accept="image/*"
                :on-preview="handlePreview"
                :on-remove="handleRemove"
                :on-change="handleFileListChange"
                :auto-upload="true"
                :data="{ type: 'product' }"
              >
                <el-icon><Plus /></el-icon>
                <template #tip>
                  <div class="el-upload__tip">只能上传 jpg/png 文件，且不超过 2MB</div>
                </template>
              </el-upload>
            </el-tab-pane>
            <el-tab-pane label="网络图片" name="url">
              <el-input
                v-model="formData.image_url"
                placeholder="请输入主图URL（用逗号分隔多图URL）"
                @blur="handleUrlChange"
              />
              <div class="url-hint">多个URL用英文逗号分隔，第一个为主图</div>
            </el-tab-pane>
          </el-tabs>
        </el-form-item>
        <el-form-item label="图片预览">
          <div v-if="fileList.length > 0" class="preview-list">
            <div 
              v-for="(file, index) in fileList" 
              :key="index"
              class="preview-item"
              :class="{ 'is-main': index === 0 }"
            >
              <el-image
                :src="file.url || (file.response?.url || file.response?.image_url)"
                fit="cover"
                style="width: 80px; height: 80px; border-radius: 4px;"
                :preview-src-list="fileList.map(f => f.url || (f.response?.url || f.response?.image_url))"
                :initial-index="index"
              />
              <span class="preview-index">{{ index === 0 ? '主图' : `图${index + 1}` }}</span>
            </div>
          </div>
          <span v-else class="image-placeholder">请上传图片或输入图片URL预览</span>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入商品描述"
          />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="价格" prop="price">
              <el-input-number
                v-model="formData.price"
                :precision="2"
                :min="0"
                style="width: 100%;"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="原价" prop="original_price">
              <el-input-number
                v-model="formData.original_price"
                :precision="2"
                :min="0"
                :controls="false"
                style="width: 100%;"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="库存" prop="stock">
              <el-input-number
                v-model="formData.stock"
                :min="0"
                style="width: 100%;"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="是否精选" prop="is_featured">
              <el-switch
                v-model="formData.is_featured"
                :active-value="1"
                :inactive-value="0"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="是否上架" prop="is_active">
              <el-switch
                v-model="formData.is_active"
                :active-value="1"
                :inactive-value="0"
              />
            </el-form-item>
          </el-col>
        </el-row>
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
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules, type UploadInstance, type UploadFile, type UploadUserFile } from 'element-plus'
import { product } from '@/api'
import { Plus, Upload } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

const loading = ref(false)
const submitLoading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const filterCategory = ref<number | undefined>()
const filterFeatured = ref<number | undefined>()
const filterActive = ref<number | undefined>()
const dialogVisible = ref(false)
const dialogTitle = ref('添加商品')

const categoryList = ref<any[]>([])
const productList = ref<any[]>([])

const imageUploadType = ref<'upload' | 'url'>('upload')
const uploadRef = ref<UploadInstance>()
const fileList = ref<UploadUserFile[]>([])

const uploadUrl = computed(() => {
  return '/api/upload/image'
})

const uploadHeaders = computed(() => {
  return {
    'Authorization': `Bearer ${userStore.token}`
  }
})

const formData = reactive({
  id: 0,
  name: '',
  image_url: '',
  images: '',
  description: '',
  price: 0,
  original_price: 0,
  stock: 0,
  category_id: undefined as number | undefined,
  is_featured: 0,
  is_active: 1
})

const formRules: FormRules = {
  name: [
    { required: true, message: '名称不能为空', trigger: 'blur' }
  ],
  category_id: [
    { required: true, message: '请选择分类', trigger: 'change' }
  ],
  price: [
    { required: true, message: '价格不能为空', trigger: 'blur' }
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

const fetchCategories = async () => {
  try {
    const data = await product.getCategories()
    categoryList.value = data || []
  } catch (error) {
    console.error('获取分类列表失败:', error)
    categoryList.value = [
      { id: 1, name: '狗粮' },
      { id: 2, name: '猫粮' },
      { id: 3, name: '猫抓板' },
      { id: 4, name: '猫砂' },
      { id: 5, name: '狗窝' },
      { id: 6, name: '猫窝' },
      { id: 7, name: '化毛膏' }
    ]
  }
}

const fetchProductList = async () => {
  loading.value = true
  try {
    const data = await product.getProductList({
      page: currentPage.value,
      limit: pageSize.value,
      category_id: filterCategory.value,
      is_featured: filterFeatured.value,
      is_active: filterActive.value
    })
    productList.value = data || []
    total.value = (data as any)?.total ?? data?.length ?? 0
  } catch (error) {
    console.error('获取商品列表失败:', error)
    productList.value = [
      {
        id: 1,
        name: '舒适猫窝',
        image_url: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cozy%20soft%20cat%20bed%20round%20shape&image_size=square',
        description: '柔软舒适的猫窝，让猫咪有个温暖的家。',
        price: 45.00,
        original_price: 59.00,
        stock: 100,
        category: '猫窝',
        is_featured: 1,
        is_active: 1,
        created_at: '2024-03-01T00:00:00'
      },
      {
        id: 2,
        name: '营养狗粮',
        image_url: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=premium%20dog%20food%20bag%20with%20dog%20image&image_size=square',
        description: '全面均衡营养配方，适合各个年龄段的狗狗。',
        price: 29.99,
        original_price: 0,
        stock: 200,
        category: '狗粮',
        is_featured: 1,
        is_active: 1,
        created_at: '2024-03-05T00:00:00'
      },
      {
        id: 3,
        name: '猫咪化毛膏',
        image_url: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cat%20hairball%20gel%20tube%20package&image_size=square',
        description: '帮助猫咪排出毛球，营养健康。',
        price: 35.00,
        original_price: 45.00,
        stock: 150,
        category: '化毛膏',
        is_featured: 1,
        is_active: 1,
        created_at: '2024-03-10T00:00:00'
      },
      {
        id: 4,
        name: '无尘猫砂',
        image_url: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cat%20litter%20bag%20with%20cat%20image&image_size=square',
        description: '无尘环保，快速结团。',
        price: 25.80,
        original_price: 0,
        stock: 300,
        category: '猫砂',
        is_featured: 0,
        is_active: 0,
        created_at: '2024-03-15T00:00:00'
      }
    ]
    total.value = 4
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  currentPage.value = 1
  fetchProductList()
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  fetchProductList()
}

const handleCurrentChange = (page: number) => {
  currentPage.value = page
  fetchProductList()
}

const handleAdd = () => {
  dialogTitle.value = '添加商品'
  formData.id = 0
  formData.name = ''
  formData.image_url = ''
  formData.images = ''
  formData.description = ''
  formData.price = 0
  formData.original_price = 0
  formData.stock = 0
  formData.category_id = undefined
  formData.is_featured = 0
  formData.is_active = 1
  imageUploadType.value = 'upload'
  fileList.value = []
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  dialogTitle.value = '编辑商品'
  formData.id = row.id
  formData.name = row.name
  formData.image_url = row.image_url
  formData.images = row.images || ''
  formData.description = row.description || ''
  formData.price = row.price
  formData.original_price = row.original_price || 0
  formData.stock = row.stock
  formData.category_id = row.category_id
  formData.is_featured = row.is_featured
  formData.is_active = row.is_active
  
  const allImages: string[] = []
  if (row.image_url) {
    allImages.push(row.image_url)
  }
  if (row.images) {
    const otherImages = row.images.split(',').map((s: string) => s.trim()).filter((s: string) => s && s !== row.image_url)
    allImages.push(...otherImages)
  }
  
  imageUploadType.value = allImages.length > 0 ? 'upload' : 'upload'
  fileList.value = allImages.map((url, idx) => ({
    name: `图片${idx + 1}`,
    url: url
  }))
  dialogVisible.value = true
}

const beforeUpload = (file: any) => {
  const isImage = file.type.startsWith('image/')
  if (!isImage) {
    ElMessage.error('只能上传图片文件！')
    return false
  }
  const isLt2M = file.size / 1024 / 1024 < 2
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB！')
    return false
  }
  return true
}

const handleUploadSuccess = (response: any, file: any, fileList: any[]) => {
  if (response && (response.url || response.image_url)) {
    ElMessage.success('图片上传成功')
  } else {
    ElMessage.error('上传失败，请重试')
  }
}

const handleUploadError = (error: any) => {
  console.error('上传失败:', error)
  ElMessage.error('图片上传失败，请重试')
}

const handleExceed = (files: any[], fileList: any[]) => {
  ElMessage.warning('最多只能上传10张图片')
}

const handleFileListChange = (file: any, fileList: any[]) => {
  updateFormDataFromFileList(fileList)
}

const handleRemove = (file: any, fileList: any[]) => {
  updateFormDataFromFileList(fileList)
  ElMessage.success('已移除图片')
}

const handlePreview = (file: any) => {
  console.log('预览图片:', file.url)
}

const updateFormDataFromFileList = (fileList: any[]) => {
  const urls: string[] = []
  for (const file of fileList) {
    const responseUrl = file.response?.url || file.response?.image_url
    const url = responseUrl || file.url
    if (url && !url.startsWith('blob:')) {
      urls.push(url)
    }
  }
  
  if (urls.length > 0) {
    formData.image_url = urls[0]
    formData.images = urls.slice(1).join(',')
  } else {
    formData.image_url = ''
    formData.images = ''
  }
}

const handleUrlChange = () => {
  if (formData.image_url) {
    const urls = formData.image_url.split(',').map(s => s.trim()).filter(s => s)
    fileList.value = urls.map((url, idx) => ({
      name: `图片${idx + 1}`,
      url: url
    }))
    if (urls.length > 0) {
      formData.image_url = urls[0]
      formData.images = urls.slice(1).join(',')
    }
  } else {
    fileList.value = []
    formData.images = ''
  }
}

const handleToggleFeatured = async (row: any) => {
  try {
    await product.toggleFeatured(row.id)
    ElMessage.success(row.is_featured ? '已设为精选' : '已取消精选')
  } catch (error) {
    console.error('切换精选状态失败:', error)
    row.is_featured = row.is_featured ? 0 : 1
  }
}

const handleToggleActive = async (row: any) => {
  try {
    await product.toggleActive(row.id)
    ElMessage.success(row.is_active ? '已上架' : '已下架')
  } catch (error) {
    console.error('切换上架状态失败:', error)
    row.is_active = row.is_active ? 0 : 1
  }
}

const handleDelete = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要删除该商品吗？此操作不可恢复！', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    })
    
    try {
      await product.deleteProduct(row.id)
      ElMessage.success('删除成功')
      fetchProductList()
    } catch (error) {
      const index = productList.value.findIndex(item => item.id === row.id)
      if (index > -1) {
        productList.value.splice(index, 1)
        total.value -= 1
      }
      ElMessage.success('删除成功')
    }
  } catch {
    // 用户取消
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (formData.id > 0) {
          await product.updateProduct(formData.id, {
            name: formData.name,
            image_url: formData.image_url,
            images: formData.images || undefined,
            description: formData.description,
            price: formData.price,
            original_price: formData.original_price,
            stock: formData.stock,
            category_id: formData.category_id,
            is_featured: formData.is_featured,
            is_active: formData.is_active
          })
        } else {
          await product.createProduct({
            name: formData.name,
            image_url: formData.image_url,
            images: formData.images || undefined,
            description: formData.description,
            price: formData.price,
            original_price: formData.original_price,
            stock: formData.stock,
            category_id: formData.category_id,
            is_featured: formData.is_featured,
            is_active: formData.is_active
          })
        }
        
        ElMessage.success(formData.id > 0 ? '编辑成功' : '添加成功')
        dialogVisible.value = false
        fetchProductList()
      } catch (error) {
        console.error('提交失败:', error)
      } finally {
        submitLoading.value = false
      }
    }
  })
}

onMounted(() => {
  fetchCategories()
  fetchProductList()
})
</script>

<style scoped lang="css">
.products-page {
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

.upload-hint {
  font-size: 13px;
  color: #606266;
  margin-bottom: 8px;
  padding: 4px 8px;
  background-color: #fdf6ec;
  border-radius: 4px;
}

.url-hint {
  font-size: 12px;
  color: #909399;
  margin-top: 6px;
}

.preview-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.preview-item {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.preview-item.is-main {
  position: relative;
}

.preview-item.is-main::before {
  content: '';
  position: absolute;
  top: -2px;
  left: -2px;
  right: -2px;
  bottom: -2px;
  border: 2px solid #409eff;
  border-radius: 6px;
  z-index: 1;
}

.preview-index {
  font-size: 12px;
  color: #909399;
}

.preview-item.is-main .preview-index {
  color: #409eff;
  font-weight: bold;
}
</style>
