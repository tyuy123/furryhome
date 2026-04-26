<template>
  <div class="product-detail-page">
    <div class="breadcrumb">
      <router-link to="/" class="breadcrumb-link">首页</router-link>
      <span class="breadcrumb-sep">/</span>
      <router-link to="/products" class="breadcrumb-link">商城</router-link>
      <span class="breadcrumb-sep">/</span>
      <span class="breadcrumb-current">{{ product.name }}</span>
    </div>
    
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>
    
    <template v-else>
      <div v-if="product.id" class="product-detail">
        <div class="product-gallery">
          <div 
            class="main-image-container" 
            @mousemove="handleMouseMove" 
            @mouseleave="handleMouseLeave"
            @mouseenter="handleMouseEnter"
          >
            <div class="main-image">
              <img 
                ref="mainImageRef"
                :src="currentImage" 
                :alt="product.name" 
                class="product-img" 
              />
              <div v-if="isZooming" class="zoom-lens" :style="zoomLensStyle"></div>
            </div>
            <div v-if="isZooming" class="zoom-view" :style="zoomViewStyle">
              <img 
                :src="currentImage" 
                :alt="product.name" 
                class="zoom-img" 
                :style="zoomImgStyle" 
              />
            </div>
          </div>
          <div v-if="productImages.length > 1" class="thumbnail-list">
            <div 
              v-for="(img, index) in productImages" 
              :key="index"
              class="thumbnail-item"
              :class="{ active: index === currentImageIndex }"
              @click="switchImage(index)"
            >
              <img :src="img" :alt="`缩略图${index + 1}`" class="thumbnail-img" />
            </div>
          </div>
        </div>
        
        <div class="product-info">
          <h1 class="product-name">{{ product.name }}</h1>
          
          <div class="product-price-section">
            <span class="product-price">¥{{ formatPrice(product.price) }}</span>
            
            <div class="rating-summary" v-if="ratingStats.total_count > 0">
              <div class="stars-small">
                <span 
                  v-for="star in 5" 
                  :key="star"
                  class="star-small"
                  :class="{ 'active': star <= Math.round(ratingStats.average_rating) }"
                >
                  ★
                </span>
              </div>
              <span class="rating-count">{{ ratingStats.total_count }} 条评价</span>
            </div>
          </div>
          
          <div class="product-description" v-if="product.description">
            <h3 class="section-title">商品描述</h3>
            <p class="description-text">{{ product.description }}</p>
          </div>
          
          <div class="product-actions">
            <div class="quantity-selector">
              <span class="quantity-label">数量：</span>
              <button class="qty-btn" @click="quantity = Math.max(1, quantity - 1)">−</button>
              <span class="qty-value">{{ quantity }}</span>
              <button class="qty-btn" @click="quantity++">+</button>
            </div>
            
            <div class="action-buttons">
              <button class="btn-add-cart" @click="handleAddToCart">
                🛒 加入购物车
              </button>
              <button class="btn-buy-now" @click="handleBuyNow">
                立即购买
              </button>
            </div>
          </div>
        </div>
      </div>
      
      <div class="reviews-section" v-if="product.id">
        <div class="section-header">
          <h2 class="section-title">用户评价</h2>
          <div class="rating-stats-card" v-if="ratingStats.total_count > 0">
            <div class="big-rating">
              <span class="rating-number">{{ ratingStats.average_rating }}</span>
              <div class="stars-big">
                <span 
                  v-for="star in 5" 
                  :key="star"
                  class="star-big"
                  :class="{ 'active': star <= Math.round(ratingStats.average_rating) }"
                >
                  ★
                </span>
              </div>
              <span class="total-count">{{ ratingStats.total_count }} 条评价</span>
            </div>
            <div class="rating-distribution">
              <div 
                v-for="(count, rating) in ratingStats.rating_distribution" 
                :key="rating"
                class="rating-bar-row"
              >
                <span class="rating-label">{{ rating }}星</span>
                <div class="rating-bar">
                  <div 
                    class="rating-bar-fill" 
                    :style="{ width: ratingStats.total_count > 0 ? (count / ratingStats.total_count * 100) + '%' : '0%' }"
                  ></div>
                </div>
                <span class="rating-count">{{ count }}</span>
              </div>
            </div>
          </div>
        </div>
        
        <div v-if="reviewsLoading" class="reviews-loading">
          <div class="loading-spinner small"></div>
          <p>加载评价中...</p>
        </div>
        
        <div v-else-if="reviews.length === 0" class="no-reviews">
          <div class="no-reviews-icon">💬</div>
          <p class="no-reviews-text">暂无评价，快来发表第一条评价吧！</p>
        </div>
        
        <div v-else class="reviews-list">
          <div v-for="review in reviews" :key="review.id" class="review-card">
            <div class="review-header">
              <div class="reviewer-info">
                <div class="reviewer-avatar">
                  <img 
                    v-if="review.user_avatar && !review.is_anonymous" 
                    :src="review.user_avatar" 
                    :alt="review.user_nickname" 
                    class="avatar-img" 
                  />
                  <span v-else class="avatar-placeholder">
                    {{ review.is_anonymous ? '匿' : (review.user_nickname?.charAt(0) || '用') }}
                  </span>
                </div>
                <div class="reviewer-details">
                  <span class="reviewer-name">
                    {{ review.is_anonymous ? '匿名用户' : (review.user_nickname || '用户') }}
                  </span>
                  <span class="review-date">{{ formatDate(review.created_at) }}</span>
                </div>
              </div>
              <div class="review-rating">
                <span 
                  v-for="star in 5" 
                  :key="star"
                  class="star-review"
                  :class="{ 'active': star <= review.rating }"
                >
                  ★
                </span>
              </div>
            </div>
            
            <div class="review-content" v-if="review.content">
              <p class="review-text">{{ review.content }}</p>
            </div>
            
            <div class="review-images" v-if="review.images && (Array.isArray(review.images) ? review.images.length : (typeof review.images === 'string' ? review.images.split(',').length : 0)) > 0">
              <img 
                v-for="(img, idx) in (Array.isArray(review.images) ? review.images : (typeof review.images === 'string' ? review.images.split(',') : []))" 
                :key="idx"
                :src="img.trim()" 
                :alt="`评价图片${idx + 1}`" 
                class="review-image"
              />
            </div>
            
            <div class="follow-review" v-if="review.has_follow">
              <div class="follow-header">
                <span class="follow-label">追评</span>
                <span class="follow-date">{{ formatDate(review.follow_created_at) }}</span>
              </div>
              <div class="follow-content" v-if="review.follow_content">
                <p class="follow-text">{{ review.follow_content }}</p>
              </div>
              <div class="follow-images" v-if="review.follow_images && (Array.isArray(review.follow_images) ? review.follow_images.length : (typeof review.follow_images === 'string' ? review.follow_images.split(',').length : 0)) > 0">
                <img 
                  v-for="(img, idx) in (Array.isArray(review.follow_images) ? review.follow_images : (typeof review.follow_images === 'string' ? review.follow_images.split(',') : []))" 
                  :key="idx"
                  :src="img.trim()" 
                  :alt="`追评图片${idx + 1}`" 
                  class="follow-image"
                />
              </div>
            </div>
          </div>
        </div>
        
        <div v-if="reviews.length > 0 && hasMoreReviews" class="load-more-section">
          <button 
            class="btn-load-more" 
            @click="loadMoreReviews"
            :disabled="loadingMoreReviews"
          >
            <span v-if="loadingMoreReviews">加载中...</span>
            <span v-else>加载更多</span>
          </button>
        </div>
      </div>
      
      <div v-else class="not-found">
        <div class="not-found-icon">😿</div>
        <p class="not-found-text">商品不存在</p>
        <button class="btn-go-back" @click="goBack">返回商城</button>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCartStore } from '@/stores/cart'
import { useUserStore } from '@/stores/user'
import { getProductById } from '@/api/product'
import { createOrder } from '@/api/order'
import { getProductReviews, getProductRatingStats } from '@/api/review'
import { getImageUrl, formatPrice, formatDate } from '@/utils'
import type { ProductReview, ProductRatingStats } from '@/types'

const route = useRoute()
const router = useRouter()
const cartStore = useCartStore()
const userStore = useUserStore()

const productId = computed(() => parseInt(route.params.id) || 0)
const product = ref<any>({})
const quantity = ref(1)
const loading = ref(false)

const currentImageIndex = ref(0)
const productImages = ref<string[]>([])

const isZooming = ref(false)
const mainImageRef = ref<HTMLImageElement | null>(null)
const zoomState = reactive({
  mouseX: 0,
  mouseY: 0,
  imgWidth: 0,
  imgHeight: 0
})

const zoomScale = 2
const lensSize = 100

const currentImage = computed(() => {
  if (productImages.value.length > 0 && currentImageIndex.value < productImages.value.length) {
    return productImages.value[currentImageIndex.value]
  }
  return product.value.image || ''
})

const zoomLensStyle = computed(() => ({
  left: `${zoomState.mouseX - lensSize / 2}px`,
  top: `${zoomState.mouseY - lensSize / 2}px`,
  width: `${lensSize}px`,
  height: `${lensSize}px`
}))

const zoomViewStyle = computed(() => ({
  width: `${lensSize * zoomScale}px`,
  height: `${lensSize * zoomScale}px`
}))

const zoomImgStyle = computed(() => {
  const x = zoomState.mouseX / zoomState.imgWidth * 100
  const y = zoomState.mouseY / zoomState.imgHeight * 100
  return {
    transform: `scale(${zoomScale})`,
    transformOrigin: `${x}% ${y}%`
  }
})

const reviews = ref<ProductReview[]>([])
const reviewsLoading = ref(false)
const loadingMoreReviews = ref(false)
const hasMoreReviews = ref(true)
const reviewsPage = ref(1)
const reviewsPageSize = 10

const ratingStats = ref<ProductRatingStats>({
  average_rating: 0,
  total_count: 0,
  rating_distribution: { '1': 0, '2': 0, '3': 0, '4': 0, '5': 0 }
})

const fetchProduct = async () => {
  if (!productId.value) return
  
  loading.value = true
  try {
    const data = await getProductById(productId.value)
    product.value = {
      id: data.id,
      name: data.name,
      price: parseFloat(data.price),
      image: getImageUrl(data.image_url),
      description: data.description || '',
      stock: data.stock || 999,
      category_id: data.category_id
    }
    
    const images: string[] = []
    if (data.image_url) {
      images.push(getImageUrl(data.image_url))
    }
    if (data.images) {
      const otherImages = data.images.split(',').map((s: string) => s.trim()).filter((s: string) => s)
      for (const img of otherImages) {
        const imgUrl = getImageUrl(img)
        if (imgUrl && !images.includes(imgUrl)) {
          images.push(imgUrl)
        }
      }
    }
    productImages.value = images
    currentImageIndex.value = 0
  } catch (error) {
    console.error('Failed to fetch product:', error)
    product.value = {}
    productImages.value = []
  } finally {
    loading.value = false
  }
}

const switchImage = (index: number) => {
  currentImageIndex.value = index
}

const handleMouseEnter = () => {
  isZooming.value = true
}

const handleMouseLeave = () => {
  isZooming.value = false
}

const handleMouseMove = (e: MouseEvent) => {
  const container = e.currentTarget as HTMLElement
  const rect = container.getBoundingClientRect()
  const mainImage = container.querySelector('.main-image') as HTMLElement
  
  if (!mainImage) return
  
  const imgRect = mainImage.getBoundingClientRect()
  
  zoomState.mouseX = Math.max(0, Math.min(imgRect.width, e.clientX - imgRect.left))
  zoomState.mouseY = Math.max(0, Math.min(imgRect.height, e.clientY - imgRect.top))
  zoomState.imgWidth = imgRect.width
  zoomState.imgHeight = imgRect.height
}

const fetchRatingStats = async () => {
  if (!productId.value) return
  
  try {
    const stats = await getProductRatingStats(productId.value)
    ratingStats.value = stats
  } catch (error) {
    console.error('Failed to fetch rating stats:', error)
  }
}

const fetchReviews = async (isLoadMore = false) => {
  if (!productId.value) return
  
  if (isLoadMore) {
    loadingMoreReviews.value = true
  } else {
    reviewsLoading.value = true
    reviewsPage.value = 1
    hasMoreReviews.value = true
  }
  
  try {
    const data = await getProductReviews(productId.value, {
      page: reviewsPage.value,
      page_size: reviewsPageSize
    })
    
    const reviewList = data || []
    
    if (isLoadMore) {
      reviews.value = [...reviews.value, ...reviewList]
    } else {
      reviews.value = reviewList
    }
    
    if (reviewList.length < reviewsPageSize) {
      hasMoreReviews.value = false
    }
  } catch (error) {
    console.error('Failed to fetch reviews:', error)
    if (!isLoadMore) {
      reviews.value = []
    }
  } finally {
    reviewsLoading.value = false
    loadingMoreReviews.value = false
  }
}

const loadMoreReviews = async () => {
  reviewsPage.value++
  await fetchReviews(true)
}

const goBack = () => {
  router.push('/products')
}

const handleAddToCart = () => {
  if (!product.value.id) return
  
  cartStore.addToCart({
    id: product.value.id,
    name: product.value.name,
    price: product.value.price,
    image: product.value.image
  }, quantity.value)
  
  alert(`已添加 ${quantity.value} 件商品到购物车`)
}

const handleBuyNow = async () => {
  if (!product.value.id) return
  
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  
  if (confirm(`确认购买 ${quantity.value} 件 ${product.value.name}？`)) {
    try {
      await createOrder({
        product_id: product.value.id,
        quantity: quantity.value,
        receiver_name: '测试用户',
        receiver_phone: '13800138000',
        receiver_address: '测试地址'
      })
      alert('下单成功！')
      router.push('/orders')
    } catch (error) {
      console.error('Order failed:', error)
      alert('下单失败，请重试')
    }
  }
}

onMounted(() => {
  fetchProduct()
  fetchRatingStats()
  fetchReviews()
})
</script>

<style scoped>
.product-detail-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 30px;
  font-size: 0.95rem;
}

.breadcrumb-link {
  color: #87ceeb;
  text-decoration: none;
  transition: color 0.3s ease;
}

.breadcrumb-link:hover {
  color: #4682b4;
}

.breadcrumb-sep {
  color: #a0826d;
}

.breadcrumb-current {
  color: #5c3a21;
  font-weight: 600;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 20px;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid rgba(135, 206, 235, 0.3);
  border-top-color: #87ceeb;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.loading-spinner.small {
  width: 24px;
  height: 24px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.product-detail {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 50px;
  margin-bottom: 50px;
}

.product-gallery {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.main-image-container {
  position: relative;
  display: flex;
  gap: 20px;
  cursor: crosshair;
}

.main-image {
  position: relative;
  width: 100%;
  max-width: 450px;
  aspect-ratio: 1/1;
  border-radius: 20px;
  overflow: hidden;
  background-color: #f9f5f0;
  border: 3px solid #f5deb3;
}

.product-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.zoom-lens {
  position: absolute;
  border: 2px solid #409eff;
  background-color: rgba(64, 158, 255, 0.1);
  pointer-events: none;
  z-index: 10;
}

.zoom-view {
  position: absolute;
  left: calc(100% + 20px);
  top: 0;
  border-radius: 20px;
  border: 3px solid #f5deb3;
  background-color: #f9f5f0;
  overflow: hidden;
  z-index: 100;
}

.zoom-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.thumbnail-list {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.thumbnail-item {
  width: 70px;
  height: 70px;
  border-radius: 10px;
  overflow: hidden;
  border: 2px solid #f5deb3;
  cursor: pointer;
  transition: all 0.3s ease;
}

.thumbnail-item:hover {
  border-color: #87ceeb;
  transform: scale(1.05);
}

.thumbnail-item.active {
  border-color: #409eff;
  box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.3);
}

.thumbnail-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-info {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.product-name {
  font-size: 1.8rem;
  color: #5c3a21;
  margin: 0;
  font-weight: bold;
  line-height: 1.4;
}

.product-price-section {
  padding: 20px;
  background: #fffaf0;
  border-radius: 15px;
  border: 2px solid #ffe4b5;
}

.product-price {
  font-size: 2rem;
  color: #ff6b6b;
  font-weight: bold;
  margin-right: 20px;
}

.rating-summary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.stars-small {
  display: flex;
  gap: 2px;
}

.star-small {
  font-size: 1rem;
  color: #ddd;
}

.star-small.active {
  color: #ffd700;
}

.rating-count {
  font-size: 0.9rem;
  color: #8b7355;
}

.product-description {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.section-title {
  font-size: 1.1rem;
  color: #5c3a21;
  margin: 0;
  font-weight: 600;
}

.description-text {
  font-size: 1rem;
  color: #8b7355;
  line-height: 1.8;
  margin: 0;
}

.product-actions {
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding-top: 10px;
  border-top: 1px dashed #f5deb3;
}

.quantity-selector {
  display: flex;
  align-items: center;
  gap: 15px;
}

.quantity-label {
  font-size: 1rem;
  color: #5c3a21;
  font-weight: 600;
}

.qty-btn {
  width: 36px;
  height: 36px;
  border: none;
  border-radius: 50%;
  background-color: #add8e6;
  color: #5c3a21;
  font-size: 1.3rem;
  font-weight: bold;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.qty-btn:hover {
  background-color: #87ceeb;
  transform: scale(1.1);
}

.qty-value {
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
  min-width: 30px;
  text-align: center;
}

.action-buttons {
  display: flex;
  gap: 15px;
}

.btn-add-cart,
.btn-buy-now {
  flex: 1;
  padding: 15px;
  font-size: 1.05rem;
  font-weight: bold;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-add-cart {
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  color: #5c3a21;
}

.btn-add-cart:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(173, 216, 230, 0.4);
}

.btn-buy-now {
  background: linear-gradient(135deg, #ff6b6b 0%, #e55555 100%);
  color: white;
}

.btn-buy-now:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(255, 107, 107, 0.4);
}

.not-found {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 20px;
}

.not-found-icon {
  font-size: 5rem;
}

.not-found-text {
  font-size: 1.3rem;
  color: #8b7355;
  margin: 0;
}

.btn-go-back {
  padding: 12px 30px;
  font-size: 1rem;
  font-weight: bold;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-go-back:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(173, 216, 230, 0.4);
}

.reviews-section {
  margin-top: 50px;
  padding-top: 30px;
  border-top: 2px solid #f5deb3;
}

.section-header {
  margin-bottom: 25px;
}

.rating-stats-card {
  margin-top: 20px;
  padding: 25px;
  background: #fffaf0;
  border-radius: 15px;
  border: 2px solid #ffe4b5;
  display: flex;
  gap: 40px;
  align-items: flex-start;
}

.big-rating {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  min-width: 150px;
}

.rating-number {
  font-size: 3rem;
  font-weight: bold;
  color: #ff8c00;
}

.stars-big {
  display: flex;
  gap: 4px;
}

.star-big {
  font-size: 1.5rem;
  color: #ddd;
}

.star-big.active {
  color: #ffd700;
}

.total-count {
  font-size: 0.95rem;
  color: #8b7355;
}

.rating-distribution {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.rating-bar-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.rating-label {
  font-size: 0.9rem;
  color: #5c3a21;
  min-width: 40px;
}

.rating-bar {
  flex: 1;
  height: 8px;
  background: #f5deb3;
  border-radius: 4px;
  overflow: hidden;
}

.rating-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #ff8c00 0%, #ffd700 100%);
  border-radius: 4px;
  transition: width 0.5s ease;
}

.rating-count {
  font-size: 0.85rem;
  color: #8b7355;
  min-width: 30px;
  text-align: right;
}

.reviews-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  gap: 15px;
  color: #8b7355;
}

.no-reviews {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  gap: 15px;
}

.no-reviews-icon {
  font-size: 4rem;
}

.no-reviews-text {
  font-size: 1.1rem;
  color: #8b7355;
  margin: 0;
}

.reviews-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.review-card {
  padding: 20px;
  background: #fffaf0;
  border-radius: 15px;
  border: 2px solid #f5deb3;
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.reviewer-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.reviewer-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  overflow: hidden;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-placeholder {
  font-size: 1rem;
  font-weight: bold;
  color: white;
}

.reviewer-details {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.reviewer-name {
  font-size: 0.95rem;
  font-weight: 600;
  color: #5c3a21;
}

.review-date {
  font-size: 0.85rem;
  color: #8b7355;
}

.review-rating {
  display: flex;
  gap: 2px;
}

.star-review {
  font-size: 1.1rem;
  color: #ddd;
}

.star-review.active {
  color: #ffd700;
}

.review-content {
  margin-bottom: 12px;
}

.review-text {
  font-size: 1rem;
  color: #5c3a21;
  line-height: 1.6;
  margin: 0;
}

.review-images {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.review-image {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: 8px;
  cursor: pointer;
  border: 2px solid #f5deb3;
}

.follow-review {
  margin-top: 20px;
  padding: 15px;
  background: #f5f9ff;
  border-radius: 12px;
  border-left: 3px solid #6b9bff;
}

.follow-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.follow-label {
  padding: 2px 10px;
  background: linear-gradient(135deg, #6b9bff 0%, #6b6bff 100%);
  color: white;
  font-size: 0.85rem;
  font-weight: 600;
  border-radius: 4px;
}

.follow-date {
  font-size: 0.85rem;
  color: #8b7355;
}

.follow-content {
  margin-bottom: 10px;
}

.follow-text {
  font-size: 0.95rem;
  color: #5c3a21;
  line-height: 1.6;
  margin: 0;
}

.follow-images {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.follow-image {
  width: 60px;
  height: 60px;
  object-fit: cover;
  border-radius: 6px;
  cursor: pointer;
  border: 1px solid #d0e0ff;
}

.load-more-section {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}

.btn-load-more {
  padding: 12px 40px;
  font-size: 1rem;
  font-weight: 600;
  color: #5c3a21;
  background: #f5deb3;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-load-more:hover:not(:disabled) {
  background: #ffe4b5;
  transform: translateY(-1px);
}

.btn-load-more:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 900px) {
  .product-detail {
    grid-template-columns: 1fr;
    gap: 30px;
  }
  
  .rating-stats-card {
    flex-direction: column;
    gap: 25px;
  }
  
  .big-rating {
    min-width: auto;
  }
}

@media (max-width: 600px) {
  .breadcrumb {
    font-size: 0.85rem;
    flex-wrap: wrap;
  }
  
  .product-name {
    font-size: 1.4rem;
  }
  
  .product-price {
    font-size: 1.6rem;
  }
  
  .action-buttons {
    flex-direction: column;
  }
  
  .rating-stats-card {
    padding: 15px;
  }
  
  .rating-number {
    font-size: 2rem;
  }
  
  .review-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
}
</style>
