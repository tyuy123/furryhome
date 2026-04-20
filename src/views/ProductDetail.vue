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
          <div class="main-image">
            <img :src="product.image" :alt="product.name" class="product-img" />
          </div>
        </div>
        
        <div class="product-info">
          <h1 class="product-name">{{ product.name }}</h1>
          
          <div class="product-price-section">
            <span class="product-price">¥{{ formatPrice(product.price) }}</span>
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
      
      <div v-else class="not-found">
        <div class="not-found-icon">😿</div>
        <p class="not-found-text">商品不存在</p>
        <button class="btn-go-back" @click="goBack">返回商城</button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCartStore } from '@/stores/cart'
import { useUserStore } from '@/stores/user'
import { getProductById } from '@/api/product'
import { createOrder } from '@/api/order'
import { getImageUrl, formatPrice } from '@/utils'

const route = useRoute()
const router = useRouter()
const cartStore = useCartStore()
const userStore = useUserStore()

const productId = computed(() => parseInt(route.params.id) || 0)
const product = ref({})
const quantity = ref(1)
const loading = ref(false)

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
  } catch (error) {
    console.error('Failed to fetch product:', error)
    product.value = {}
  } finally {
    loading.value = false
  }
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

@keyframes spin {
  to { transform: rotate(360deg); }
}

.product-detail {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 50px;
}

.product-gallery {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.main-image {
  width: 100%;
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

@media (max-width: 900px) {
  .product-detail {
    grid-template-columns: 1fr;
    gap: 30px;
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
}
</style>
