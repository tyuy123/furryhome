<template>
  <div class="home-page">
    <div class="grid-layout">
      <section class="hero-panel">
        <div class="hero-bg">
          <img 
            src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=happy%20golden%20retriever%20dog%20and%20cute%20tabby%20cat%20sitting%20together%20in%20cozy%20living%20room%20with%20sunlight%20warm%20atmosphere&image_size=landscape_16_9" 
            :alt="t('common.home')" 
            class="hero-bg-img" 
          />
        </div>
        <div class="hero-content">
          <h2 class="hero-title">
            {{ t('home.heroTitleLine1') }}<br />
            {{ t('home.heroTitleLine2') }}
          </h2>
          <p class="hero-subtitle">
            {{ t('home.heroSubtitle') }}
          </p>
          <div class="hero-buttons">
            <button class="btn btn-primary" @click="goLogin" v-if="!userStore.isLoggedIn">{{ t('home.startSharing') }}</button>
            <button class="btn btn-primary" @click="showUploadModal = true" v-else>
              <span>📸</span> {{ t('home.uploadPetPhoto') }}
            </button>
            <button class="btn btn-secondary" @click="goProducts">{{ t('home.exploreShop') }}</button>
          </div>
        </div>
      </section>
      
      <section class="videos-section top-right">
        <div class="section-header">
          <h2 class="section-title">{{ t('home.featuredVideosSection') }}</h2>
          <div class="decoration">
            <span class="arrow">↶</span>
            <span class="heart">❤️</span>
          </div>
        </div>
        <div class="video-cards horizontal">
          <div v-if="loadingVideos" class="loading-placeholder">
            <span>{{ t('common.loading') }}</span>
          </div>
          <template v-else>
            <VideoCard v-for="video in featuredVideos" :key="video.id" :video="video" @view-detail="handleViewVideoDetail" />
            <div v-if="featuredVideos.length === 0" class="empty-videos">
              <span>{{ t('home.noFeaturedVideos') }}</span>
            </div>
          </template>
        </div>
      </section>
      
      <section class="pets-section bottom-left">
        <div class="section-header">
          <h2 class="section-title">{{ t('home.featuredPetsSection') }}</h2>
          <div class="decoration">
            <span class="heart">❤️</span>
            <span class="heart">❤️</span>
          </div>
        </div>
        <div class="pet-cards horizontal">
          <div v-if="loadingPets" class="loading-placeholder">
            <span>{{ t('common.loading') }}</span>
          </div>
          <template v-else>
            <PetCard v-for="pet in bottomLeftPets" :key="pet.id" :pet="pet" @view-detail="handleViewPetDetail" />
            <div v-if="bottomLeftPets.length === 0" class="empty-pets">
              <span>{{ t('home.noFeaturedPets') }}</span>
            </div>
          </template>
        </div>
      </section>
      
      <section class="products-section">
        <div class="section-header">
          <h2 class="section-title">{{ t('home.featuredProductsSection') }}</h2>
          <div class="decoration">
            <span class="heart">❤️</span>
          </div>
          <button class="btn-view-more" @click="goProducts">{{ t('home.viewMore') }} →</button>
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
        <h2 class="upload-title">{{ t('home.uploadPetTitle') }}</h2>
        <div class="upload-form">
          <div class="upload-field">
            <label class="upload-label">{{ t('home.petPhoto') }}</label>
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
                <span class="upload-text">{{ t('home.clickToUpload') }}</span>
              </div>
              <img v-else :src="previewImage" class="preview-img" />
            </div>
          </div>
          
          <div class="upload-field">
            <label class="upload-label">{{ t('home.petName') }} <span style="color: #f5576c;">*</span></label>
            <input 
              type="text" 
              v-model="uploadForm.name"
              class="upload-input"
              :placeholder="t('pet.petNamePlaceholder')"
            />
          </div>
          
          <div class="upload-field">
            <label class="upload-label">{{ t('home.description') }}</label>
            <textarea 
              v-model="uploadForm.description"
              class="upload-textarea"
              :placeholder="t('home.shareStory')"
              rows="3"
            />
          </div>
        </div>
        <div class="upload-footer">
          <button class="btn btn-cancel" @click="showUploadModal = false">{{ t('common.cancel') }}</button>
          <button 
            class="btn btn-primary" 
            :disabled="!canSubmit || uploading"
            @click="handleSubmitPet"
          >
            <span v-if="uploading">{{ t('upload.uploading') }}</span>
            <span v-else>{{ t('common.submit') }}</span>
          </button>
        </div>
      </div>
    </div>
    
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'
import { getFeaturedPets, uploadImage, createPet } from '@/api/pet'
import { getFeaturedProducts } from '@/api/product'
import { getVideos } from '@/api/video'
import { getImageUrl, getDefaultProducts } from '@/utils'
import PetCard from '@/components/PetCard.vue'
import VideoCard from '@/components/VideoCard.vue'
import ProductCard from '@/components/ProductCard.vue'

const router = useRouter()
const { t } = useI18n()
const userStore = useUserStore()
const cartStore = useCartStore()

const products = ref([])
const loadingProducts = ref(false)
const loadingPets = ref(false)
const loadingVideos = ref(false)
const uploading = ref(false)

const allFeaturedPets = ref([])
const featuredVideos = ref([])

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
        username: pet.owner?.nickname || pet.owner?.username || t('pet.unknownUser'),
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

const fetchFeaturedVideos = async () => {
  loadingVideos.value = true
  try {
    const data = await getVideos({ limit: 4 })
    if (data && data.length > 0) {
      featuredVideos.value = data
    } else {
      featuredVideos.value = []
    }
  } catch (error) {
    console.error('Failed to fetch videos:', error)
    featuredVideos.value = []
  } finally {
    loadingVideos.value = false
  }
}

const triggerFileInput = () => {
  fileInputRef.value?.click()
}

const handleFileChange = (event: Event) => {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (file) {
    if (!file.type.startsWith('image/')) {
      alert(t('home.pleaseSelectImage'))
      return
    }
    
    const reader = new FileReader()
    reader.onload = (e) => {
      previewImage.value = e.target?.result as string
    }
    reader.readAsDataURL(file)
  }
}

const handleSubmitPet = async () => {
  if (!canSubmit.value || uploading.value) return
  
  uploading.value = true
  
  try {
    if (!userStore.isLoggedIn) {
      alert(t('home.pleaseLogin'))
      showUploadModal.value = false
      router.push('/login')
      return
    }
    
    const fileInput = fileInputRef.value as HTMLInputElement | null
    const file = fileInput?.files?.[0]
    
    if (!file) {
      alert(t('home.pleaseSelectImage'))
      return
    }
    
    const uploadResult = await uploadImage(file)
    const imageUrl = uploadResult.url || uploadResult.file_url
    
    await createPet({
      name: uploadForm.name,
      image_url: imageUrl,
      description: uploadForm.description
    })
    
    alert(t('home.uploadSuccessMessage'))
    showUploadModal.value = false
    
    uploadForm.name = ''
    uploadForm.description = ''
    previewImage.value = ''
    if (fileInputRef.value) {
      (fileInputRef.value as HTMLInputElement).value = ''
    }
    
    fetchFeaturedPets()
    
  } catch (error) {
    console.error('上传失败:', error)
    const err = error as Error
    alert(err.message || t('upload.uploadFailed'))
  } finally {
    uploading.value = false
  }
}

const handleBuyProduct = (product: { id: number; name: string; price: number; image: string }) => {
  cartStore.addToCart(product, 1)
  router.push('/cart')
}

const handleAddToCart = (product: { id: number; name: string; price: number; image: string }) => {
  cartStore.addToCart(product, 1)
  alert(t('product.addSuccess'))
}

const handleViewPetDetail = (pet: { id: number }) => {
  router.push(`/pets/${pet.id}`)
}

const handleViewVideoDetail = (videoId: number) => {
  router.push(`/videos/${videoId}`)
}

onMounted(() => {
  fetchProducts()
  fetchFeaturedPets()
  fetchFeaturedVideos()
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

.videos-section {
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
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

.pet-cards,
.video-cards {
  display: grid;
  gap: 20px;
  align-items: start;
}

.pet-cards.horizontal,
.video-cards.horizontal {
  grid-template-columns: repeat(4, 1fr);
}

.empty-pets,
.empty-videos {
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
