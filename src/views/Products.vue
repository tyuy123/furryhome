<template>
  <div class="products-page">
    <div class="page-header">
      <h1 class="page-title">{{ t('product.shopTitle') }}</h1>
      <p class="page-subtitle">{{ t('product.shopSubtitle') }}</p>
    </div>
    
    <div class="products-grid">
      <div 
        v-for="product in products" 
        :key="product.id" 
        class="product-card"
        @click="goDetail(product.id)"
      >
        <div class="product-image">
          <img :src="product.image" :alt="product.name" class="product-img" />
        </div>
        <div class="product-info">
          <h3 class="product-name">{{ product.name }}</h3>
          <div class="product-row">
            <span class="product-price">¥{{ formatPrice(product.price) }}</span>
            <div class="product-actions" @click.stop>
              <button class="cart-btn" @click="handleAddToCart(product)">🛒</button>
            </div>
          </div>
        </div>
      </div>
      
      <div v-if="loading" class="loading-skeleton" v-for="i in 6" :key="`skeleton-${i}`">
        <div class="skeleton-image"></div>
        <div class="skeleton-info">
          <div class="skeleton-line short"></div>
          <div class="skeleton-line medium"></div>
        </div>
      </div>
    </div>
    
    <div v-if="!loading && products.length === 0" class="empty-state">
      <div class="empty-icon">📦</div>
      <p class="empty-text">{{ t('product.noProduct') }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useCartStore } from '@/stores/cart'
import { getProducts } from '@/api/product'
import { getImageUrl, formatPrice, getDefaultProducts } from '@/utils'

const router = useRouter()
const { t } = useI18n()
const cartStore = useCartStore()

const products = ref<any[]>([])
const loading = ref(false)

const fetchProducts = async () => {
  loading.value = true
  try {
    const data = await getProducts({ limit: 20 })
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
    loading.value = false
  }
}

const goDetail = (productId: number) => {
  router.push(`/products/${productId}`)
}

const handleAddToCart = (product: any) => {
  cartStore.addToCart(product, 1)
  alert(t('product.addSuccess'))
}

onMounted(() => {
  fetchProducts()
})
</script>

<style scoped>
.products-page {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  margin-bottom: 30px;
  text-align: center;
}

.page-title {
  font-size: 2.2rem;
  color: #5c3a21;
  margin: 0 0 10px 0;
  font-weight: bold;
}

.page-subtitle {
  font-size: 1.1rem;
  color: #8b7355;
  margin: 0;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 25px;
}

.product-card {
  background: white;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
  border: 3px solid #f5deb3;
  cursor: pointer;
  transition: all 0.3s ease;
}

.product-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.12);
}

.product-image {
  width: 100%;
  aspect-ratio: 1/1;
  overflow: hidden;
  background-color: #f9f5f0;
}

.product-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.product-card:hover .product-img {
  transform: scale(1.05);
}

.product-info {
  padding: 18px;
}

.product-name {
  font-size: 1.1rem;
  color: #5c3a21;
  margin: 0 0 12px 0;
  font-weight: bold;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.product-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.product-price {
  font-size: 1.4rem;
  color: #ff6b6b;
  font-weight: bold;
}

.product-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

.cart-btn {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  border: none;
  background-color: #add8e6;
  font-size: 1.3rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.cart-btn:hover {
  background-color: #87ceeb;
  transform: scale(1.1);
}

.loading-skeleton {
  background: white;
  border-radius: 20px;
  overflow: hidden;
  border: 3px solid #f5deb3;
}

.skeleton-image {
  width: 100%;
  aspect-ratio: 1/1;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}

.skeleton-info {
  padding: 18px;
}

.skeleton-line {
  height: 16px;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
  margin-bottom: 8px;
}

.skeleton-line.short {
  width: 60%;
}

.skeleton-line.medium {
  width: 40%;
  margin-bottom: 0;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.empty-state {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  gap: 15px;
}

.empty-state .empty-icon {
  font-size: 4rem;
}

.empty-state .empty-text {
  font-size: 1.2rem;
  color: #8b7355;
  margin: 0;
}

@media (max-width: 600px) {
  .products-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 15px;
  }
  
  .page-title {
    font-size: 1.8rem;
  }
  
  .product-info {
    padding: 12px;
  }
  
  .product-name {
    font-size: 0.95rem;
  }
  
  .product-price {
    font-size: 1.1rem;
  }
}
</style>
