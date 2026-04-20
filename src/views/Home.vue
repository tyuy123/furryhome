<template>
  <div class="home-page">
    <div class="grid-layout">
      <section class="hero-panel">
        <div class="hero-bg">
          <img 
            src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=happy%20golden%20retriever%20dog%20and%20cute%20tabby%20cat%20sitting%20together%20in%20cozy%20living%20room%20with%20sunlight%20warm%20atmosphere&image_size=landscape_16_9" 
            alt="背景" 
            class="hero-bg-img" 
          />
        </div>
        <div class="hero-content">
          <h2 class="hero-title">
            分享快乐瞬间，<br />
            宠爱你的毛孩子！
          </h2>
          <p class="hero-subtitle">
            欢迎来到"毛茸茸的家"——你的宠物社交与购物乐园。
          </p>
          <div class="hero-buttons">
            <button class="btn btn-primary" @click="goLogin" v-if="!userStore.isLoggedIn">开始分享</button>
            <button class="btn btn-primary" @click="showUploadModal = true" v-else>
              <span>📸</span> 上传宠物照片
            </button>
            <button class="btn btn-secondary" @click="goProducts">探索商城</button>
          </div>
        </div>
      </section>
      
      <section class="pets-section top-right">
        <div class="section-header">
          <h2 class="section-title">本周精选宠物瞬间</h2>
          <div class="decoration">
            <span class="arrow">↶</span>
            <span class="heart">❤️</span>
          </div>
        </div>
        <div class="pet-cards horizontal">
          <div v-if="loadingPets" class="loading-placeholder">
            <span>加载中...</span>
          </div>
          <template v-else>
            <PetCard v-for="pet in topRightPets" :key="pet.id" :pet="pet" @view-detail="handleViewPetDetail" />
            <div v-if="topRightPets.length === 0" class="empty-pets">
              <span>暂无精选宠物</span>
            </div>
          </template>
        </div>
      </section>
      
      <section class="pets-section bottom-left">
        <div class="section-header">
          <h2 class="section-title">本周精选宠物瞬间</h2>
          <div class="decoration">
            <span class="heart">❤️</span>
            <span class="heart">❤️</span>
          </div>
        </div>
        <div class="pet-cards horizontal">
          <div v-if="loadingPets" class="loading-placeholder">
            <span>加载中...</span>
          </div>
          <template v-else>
            <PetCard v-for="pet in bottomLeftPets" :key="pet.id" :pet="pet" @view-detail="handleViewPetDetail" />
            <div v-if="bottomLeftPets.length === 0" class="empty-pets">
              <span>暂无精选宠物</span>
            </div>
          </template>
        </div>
      </section>
      
      <section class="products-section">
        <div class="section-header">
          <h2 class="section-title">毛孩子精品推荐</h2>
          <div class="decoration">
            <span class="heart">❤️</span>
          </div>
          <button class="btn-view-more" @click="goProducts">查看更多 →</button>
        </div>
        <div class="product-cards">
          <ProductCard 
            v-for="product in products" 
            :key="product.id" 
            :product="product"
            @buy="handleBuyProduct"
            @add-to-cart="handleAddToCart"
          />
        </div>
      </section>
    </div>
    
    <div v-if="showUploadModal" class="auth-modal">
      <div class="upload-modal">
        <h2 class="upload-title">上传宠物照片</h2>
        <div class="upload-form">
          <div class="upload-field">
            <label class="upload-label">宠物照片</label>
            <div class="upload-area" @click="triggerFileInput">
              <input 
                type="file" 
                ref="fileInputRef"
                accept="image/*"
                @change="handleFileChange"
                style="display: none;"
              />
              <div v-if="!previewImage" class="upload-placeholder">
                <span class="upload-icon">📷</span>
                <span class="upload-text">点击上传图片</span>
              </div>
              <img v-else :src="previewImage" class="preview-img" />
            </div>
          </div>
          
          <div class="upload-field">
            <label class="upload-label">宠物名称 <span style="color: #f5576c;">*</span></label>
            <input 
              type="text" 
              v-model="uploadForm.name"
              class="upload-input"
              placeholder="请输入宠物名称"
            />
          </div>
          
          <div class="upload-field">
            <label class="upload-label">描述</label>
            <textarea 
              v-model="uploadForm.description"
              class="upload-textarea"
              placeholder="分享一下这张照片的故事吧..."
              rows="3"
            />
          </div>
        </div>
        <div class="upload-footer">
          <button class="btn btn-cancel" @click="showUploadModal = false">取消</button>
          <button 
            class="btn btn-primary" 
            :disabled="!canSubmit || uploading"
            @click="handleSubmitPet"
          >
            <span v-if="uploading">上传中...</span>
            <span v-else>提交</span>
          </button>
        </div>
      </div>
    </div>
    
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'
import { getFeaturedPets, uploadImage, createPet } from '@/api/pet'
import { getFeaturedProducts } from '@/api/product'
import { getImageUrl, getDefaultProducts } from '@/utils'
import PetCard from '@/components/PetCard.vue'
import ProductCard from '@/components/ProductCard.vue'

const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()

const products = ref([])
const loadingProducts = ref(false)
const loadingPets = ref(false)
const uploading = ref(false)

const allFeaturedPets = ref([])

const fileInputRef = ref(null)
const previewImage = ref('')
const uploadForm = reactive({
  name: '',
  description: ''
})

const showUploadModal = ref(false)

const canSubmit = computed(() => {
  return uploadForm.name && previewImage
})

const topRightPets = computed(() => allFeaturedPets.value.slice(0, 4))
const bottomLeftPets = computed(() => allFeaturedPets.value.slice(4, 8))

const goLogin = () => {
  router.push('/login')
}

const goProducts = () => {
  router.push('/products')
}

const fetchProducts = async () => {
  loadingProducts.value = true
  try {
    const data = await getFeaturedProducts({ limit: 3 })
    if (data && data.length > 0) {
      products.value = data.map(p => ({
        id: p.id,
        name: p.name,
        price: parseFloat(p.price),
        image: getImageUrl(p.image_url)
      }))
    } else {
      products.value = getDefaultProducts()
    }
  } catch (error) {
    console.error('Failed to fetch products:', error)
    products.value = getDefaultProducts()
  } finally {
    loadingProducts.value = false
  }
}

const fetchFeaturedPets = async () => {
  loadingPets.value = true
  try {
    const data = await getFeaturedPets({ limit: 8 })
    if (data && data.length > 0) {
      allFeaturedPets.value = data.map(pet => ({
        id: pet.id,
        name: pet.name,
        username: pet.owner?.nickname || pet.owner?.username || '匿名用户',
        likes: pet.likes_count || 0,
        comments: pet.comments_count || 0,
        image: getImageUrl(pet.image_url),
        image_url: getImageUrl(pet.image_url)
      }))
    } else {
      allFeaturedPets.value = []
    }
  } catch (error) {
    console.error('Failed to fetch pets:', error)
    allFeaturedPets.value = []
  } finally {
    loadingPets.value = false
  }
}

const triggerFileInput = () => {
  fileInputRef.value?.click()
}

const handleFileChange = (event) => {
  const file = event.target.files[0]
  if (file) {
    if (!file.type.startsWith('image/')) {
      alert('请选择图片文件')
      return
    }
    
    const reader = new FileReader()
    reader.onload = (e) => {
      previewImage.value = e.target.result
    }
    reader.readAsDataURL(file)
  }
}

const handleSubmitPet = async () => {
  if (!canSubmit.value || uploading.value) return
  
  uploading.value = true
  
  try {
    if (!userStore.isLoggedIn) {
      alert('请先登录')
      showUploadModal.value = false
      router.push('/login')
      return
    }
    
    const fileInput = fileInputRef.value
    const file = fileInput?.files?.[0]
    
    if (!file) {
      alert('请选择图片文件')
      return
    }
    
    const uploadResult = await uploadImage(file)
    const imageUrl = uploadResult.url || uploadResult.file_url
    
    await createPet({
      name: uploadForm.name,
      image_url: imageUrl,
      description: uploadForm.description
    })
    
    alert('上传成功！等待管理员审核后将会展示在精选列表中。')
    showUploadModal.value = false
    
    uploadForm.name = ''
    uploadForm.description = ''
    previewImage.value = ''
    if (fileInputRef.value) {
      fileInputRef.value.value = ''
    }
    
    fetchFeaturedPets()
    
  } catch (error) {
    console.error('上传失败:', error)
    alert(error.message || '上传失败，请重试')
  } finally {
    uploading.value = false
  }
}

const handleBuyProduct = (product) => {
  cartStore.addToCart(product, 1)
  router.push('/cart')
}

const handleAddToCart = (product) => {
  cartStore.addToCart(product, 1)
  alert('已添加到购物车')
}

const handleViewPetDetail = (pet) => {
  router.push(`/pets/${pet.id}`)
}

onMounted(() => {
  fetchProducts()
  fetchFeaturedPets()
})
</script>

<style scoped>
.grid-layout {
  display: grid;
  grid-template-columns: 1.2fr 0.8fr;
  grid-template-rows: auto auto;
  gap: 40px;
}

.grid-layout > * {
  align-self: stretch;
}

.hero-panel {
  grid-column: 1;
  grid-row: 1;
  position: relative;
  border-radius: 30px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  min-height: 400px;
}

.hero-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
}

.hero-bg-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.hero-content {
  position: relative;
  z-index: 2;
  padding: 60px 50px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 25px;
  width: 50%;
  height: 100%;
  background: linear-gradient(to right, rgba(255, 250, 240, 0.95), rgba(255, 250, 240, 0.7), transparent);
}

.hero-title {
  font-size: 2.8rem;
  font-weight: bold;
  color: #5c3a21;
  line-height: 1.3;
  margin: 0;
}

.hero-subtitle {
  font-size: 1.2rem;
  color: #8b7355;
  line-height: 1.6;
  margin: 0;
}

.hero-buttons {
  display: flex;
  gap: 20px;
  margin-top: 15px;
}

.btn {
  padding: 15px 40px;
  font-size: 1.3rem;
  font-weight: bold;
  border: none;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary {
  background-color: #add8e6;
  color: #5c3a21;
}

.btn-primary:hover:not(:disabled) {
  background-color: #87ceeb;
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(173, 216, 230, 0.4);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-secondary {
  background-color: #ffdab9;
  color: #5c3a21;
}

.btn-secondary:hover {
  background-color: #ffcba4;
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(255, 218, 185, 0.4);
}

.btn-cancel {
  background-color: #f0f0f0;
  color: #666;
}

.btn-cancel:hover {
  background-color: #e0e0e0;
}

.pets-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.top-right {
  grid-column: 2;
  grid-row: 1;
}

.bottom-left {
  grid-column: 1;
  grid-row: 2;
}

.products-section {
  grid-column: 2;
  grid-row: 2;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
}

.section-title {
  font-size: 1.8rem;
  color: #5c3a21;
  margin: 0;
  font-weight: bold;
}

.decoration {
  display: flex;
  align-items: center;
  gap: 5px;
}

.arrow {
  font-size: 2rem;
  color: #8b7355;
}

.heart {
  font-size: 1.5rem;
  color: #ff6b6b;
}

.btn-view-more {
  padding: 8px 20px;
  font-size: 0.95rem;
  font-weight: 600;
  color: #87ceeb;
  background: transparent;
  border: 2px solid #87ceeb;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-view-more:hover {
  background-color: #87ceeb;
  color: white;
}

.pet-cards {
  display: grid;
  gap: 20px;
  align-items: start;
}

.pet-cards.horizontal {
  grid-template-columns: repeat(4, 1fr);
}

.empty-pets {
  grid-column: 1 / -1;
  text-align: center;
  padding: 40px;
  color: #999;
}

.product-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  align-items: start;
}

.auth-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1000;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  overflow-y: auto;
  backdrop-filter: blur(4px);
}

.upload-modal {
  background-color: white;
  border-radius: 20px;
  padding: 30px;
  width: 100%;
  max-width: 500px;
}

.upload-title {
  font-size: 1.5rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 20px 0;
  text-align: center;
}

.upload-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.upload-field {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.upload-label {
  font-size: 0.95rem;
  font-weight: 500;
  color: #5c3a21;
}

.upload-area {
  border: 2px dashed #d4c5b8;
  border-radius: 15px;
  padding: 30px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.upload-area:hover {
  border-color: #87ceeb;
  background-color: #f0f8ff;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.upload-icon {
  font-size: 3rem;
}

.upload-text {
  color: #999;
  font-size: 0.95rem;
}

.preview-img {
  max-width: 200px;
  max-height: 200px;
  border-radius: 10px;
  object-fit: cover;
}

.upload-input {
  padding: 12px 16px;
  border: 1px solid #d4c5b8;
  border-radius: 10px;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.3s ease;
}

.upload-input:focus {
  border-color: #87ceeb;
}

.upload-textarea {
  padding: 12px 16px;
  border: 1px solid #d4c5b8;
  border-radius: 10px;
  font-size: 1rem;
  outline: none;
  resize: none;
  transition: border-color 0.3s ease;
  font-family: inherit;
}

.upload-textarea:focus {
  border-color: #87ceeb;
}

.upload-footer {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  margin-top: 10px;
}

@media (max-width: 1400px) {
  .grid-layout {
    grid-template-columns: 1fr;
  }
  
  .hero-panel {
    grid-column: 1;
    grid-row: 1;
  }
  
  .top-right {
    grid-column: 1;
    grid-row: 2;
  }
  
  .bottom-left {
    grid-column: 1;
    grid-row: 3;
  }
  
  .products-section {
    grid-column: 1;
    grid-row: 4;
  }
  
  .pet-cards.horizontal {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .product-cards {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .hero-content {
    width: 100%;
    background: rgba(255, 250, 240, 0.85);
  }
}

@media (max-width: 768px) {
  .main-content {
    padding: 10px;
  }
  
  .hero-panel {
    min-height: 300px;
  }
  
  .hero-content {
    padding: 30px 20px;
    width: 100%;
    background: rgba(255, 250, 240, 0.9);
  }
  
  .hero-title {
    font-size: 1.8rem;
  }
  
  .hero-buttons {
    flex-direction: column;
  }
  
  .btn {
    width: 100%;
    text-align: center;
  }
  
  .pet-cards.horizontal {
    grid-template-columns: 1fr;
  }
  
  .product-cards {
    grid-template-columns: 1fr;
  }
  
  .upload-modal {
    padding: 20px;
    margin: 10px;
  }
}
</style>
