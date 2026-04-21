<template>
  <Teleport to="body">
    <div v-if="visible" class="search-modal-overlay" @click.self="closeModal">
      <div class="search-modal">
        <div class="modal-header">
          <h3 class="modal-title">{{ t('search.results') }}: "{{ keyword }}"</h3>
          <button class="modal-close" @click="closeModal">×</button>
        </div>
        
        <div class="modal-body">
          <div v-if="loading" class="loading-state">
            <div class="loading-spinner"></div>
            <p>{{ t('common.loading') }}</p>
          </div>
          
          <div v-else class="search-results">
            <div v-if="pets.length > 0" class="result-section">
              <h4 class="section-title">
                🐾 {{ t('search.pets') }} ({{ pets.length }})
              </h4>
              <div class="results-grid pets-grid">
                <div 
                  v-for="pet in pets" 
                  :key="pet.id" 
                  class="result-card pet-card"
                  @click="goToPet(pet.id)"
                >
                  <div class="result-image">
                    <img :src="getImageUrl(pet.image_url)" :alt="pet.name" class="result-img" />
                  </div>
                  <div class="result-info">
                    <h5 class="result-name">{{ pet.name }}</h5>
                    <p class="result-desc" v-if="pet.description">{{ truncateText(pet.description, 50) }}</p>
                    <div class="result-stats">
                      <span class="stat">❤️ {{ pet.likes_count }}</span>
                      <span class="stat">💬 {{ pet.comments_count }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div v-if="products.length > 0" class="result-section">
              <h4 class="section-title">
                🛍️ {{ t('search.products') }} ({{ products.length }})
              </h4>
              <div class="results-grid products-grid">
                <div 
                  v-for="product in products" 
                  :key="product.id" 
                  class="result-card product-card"
                >
                  <div class="result-image" @click="goToProduct(product.id)">
                    <img :src="getImageUrl(product.image_url)" :alt="product.name" class="result-img" />
                  </div>
                  <div class="result-info">
                    <h5 class="result-name" @click="goToProduct(product.id)">{{ product.name }}</h5>
                    <p class="result-desc" v-if="product.description">{{ truncateText(product.description, 50) }}</p>
                    <div class="product-footer">
                      <span class="product-price">¥{{ formatPrice(product.price) }}</span>
                      <div class="product-actions">
                        <button 
                          class="action-btn cart-btn" 
                          @click="addToCart(product)"
                          :title="t('product.addToCart')"
                        >
                          🛒
                        </button>
                        <button 
                          class="action-btn buy-btn" 
                          @click="buyNow(product)"
                          :title="t('product.buyNow')"
                        >
                          💰
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div v-if="pets.length === 0 && products.length === 0" class="no-results">
              <div class="no-results-icon">🔍</div>
              <p class="no-results-text">{{ t('search.noResults') }}</p>
              <p class="no-results-hint">{{ t('search.tryOther') }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useCartStore } from '@/stores/cart'
import { search } from '@/api/search'
import { getImageUrl, formatPrice } from '@/utils'
import type { Pet, Product, SearchResult } from '@/types'

const router = useRouter()
const { t } = useI18n()
const cartStore = useCartStore()

const props = defineProps<{
  visible: boolean
  keyword: string
}>()

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
}>()

const loading = ref(false)
const pets = ref<Pet[]>([])
const products = ref<Product[]>([])

const closeModal = () => {
  emit('update:visible', false)
}

const performSearch = async () => {
  if (!props.keyword || !props.keyword.trim()) {
    pets.value = []
    products.value = []
    return
  }
  
  loading.value = true
  try {
    const result: SearchResult = await search(props.keyword.trim(), 20)
    pets.value = result.pets || []
    products.value = result.products || []
  } catch (error) {
    console.error('Search failed:', error)
    pets.value = []
    products.value = []
  } finally {
    loading.value = false
  }
}

const truncateText = (text: string, maxLength: number): string => {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

const goToPet = (petId: number) => {
  closeModal()
  router.push(`/pets/${petId}`)
}

const goToProduct = (productId: number) => {
  closeModal()
  router.push(`/products/${productId}`)
}

const addToCart = (product: Product) => {
  const cartItem = {
    id: product.id,
    name: product.name,
    price: parseFloat(String(product.price)),
    image: getImageUrl(product.image_url)
  }
  cartStore.addToCart(cartItem, 1)
  alert(t('product.addSuccess'))
}

const buyNow = (product: Product) => {
  const cartItem = {
    id: product.id,
    name: product.name,
    price: parseFloat(String(product.price)),
    image: getImageUrl(product.image_url)
  }
  cartStore.clearCart()
  cartStore.addToCart(cartItem, 1)
  closeModal()
  router.push('/order-confirm')
}

watch(() => props.keyword, () => {
  if (props.visible && props.keyword) {
    performSearch()
  }
})

watch(() => props.visible, (newVal) => {
  if (newVal && props.keyword) {
    performSearch()
  }
})
</script>

<style scoped>
.search-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.search-modal {
  background: #fffaf0;
  border-radius: 20px;
  width: 100%;
  max-width: 900px;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 3px solid #ffdab9;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 25px;
  border-bottom: 2px solid #f5deb3;
  background: #fff8e6;
}

.modal-title {
  font-size: 1.3rem;
  color: #5c3a21;
  margin: 0;
  font-weight: bold;
}

.modal-close {
  width: 36px;
  height: 36px;
  border: none;
  background: #ff6b6b;
  color: white;
  border-radius: 50%;
  font-size: 1.5rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.modal-close:hover {
  background: #e55555;
  transform: scale(1.1);
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  gap: 15px;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f5deb3;
  border-top-color: #87ceeb;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.search-results {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.result-section {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.section-title {
  font-size: 1.1rem;
  color: #5c3a21;
  margin: 0;
  font-weight: bold;
  padding-bottom: 8px;
  border-bottom: 2px dashed #f5deb3;
}

.results-grid {
  display: grid;
  gap: 15px;
}

.pets-grid {
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
}

.products-grid {
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
}

.result-card {
  display: flex;
  gap: 15px;
  padding: 15px;
  background: white;
  border-radius: 15px;
  border: 2px solid #f5deb3;
  transition: all 0.3s ease;
  cursor: pointer;
}

.result-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
  border-color: #87ceeb;
}

.product-card {
  cursor: default;
}

.product-card .result-image,
.product-card .result-name {
  cursor: pointer;
}

.result-image {
  width: 80px;
  height: 80px;
  border-radius: 12px;
  overflow: hidden;
  flex-shrink: 0;
  background: #f9f5f0;
}

.result-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.result-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.result-name {
  font-size: 1rem;
  color: #5c3a21;
  margin: 0;
  font-weight: bold;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.result-name:hover {
  color: #ff6b6b;
}

.result-desc {
  font-size: 0.85rem;
  color: #8b7355;
  margin: 0;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.result-stats {
  display: flex;
  gap: 15px;
  margin-top: auto;
}

.stat {
  font-size: 0.85rem;
  color: #8b7355;
}

.product-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: auto;
}

.product-price {
  font-size: 1.2rem;
  color: #ff6b6b;
  font-weight: bold;
}

.product-actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  width: 36px;
  height: 36px;
  border: none;
  border-radius: 50%;
  font-size: 1.2rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.cart-btn {
  background: #add8e6;
}

.cart-btn:hover {
  background: #87ceeb;
  transform: scale(1.1);
}

.buy-btn {
  background: #ff6b6b;
}

.buy-btn:hover {
  background: #e55555;
  transform: scale(1.1);
}

.no-results {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  gap: 15px;
  text-align: center;
}

.no-results-icon {
  font-size: 4rem;
}

.no-results-text {
  font-size: 1.2rem;
  color: #5c3a21;
  font-weight: bold;
  margin: 0;
}

.no-results-hint {
  font-size: 0.95rem;
  color: #8b7355;
  margin: 0;
}

@media (max-width: 768px) {
  .search-modal-overlay {
    padding: 10px;
  }
  
  .search-modal {
    max-height: 90vh;
  }
  
  .modal-header {
    padding: 15px 20px;
  }
  
  .modal-title {
    font-size: 1.1rem;
  }
  
  .results-grid {
    grid-template-columns: 1fr;
  }
  
  .result-card {
    padding: 12px;
  }
  
  .result-image {
    width: 70px;
    height: 70px;
  }
}
</style>
