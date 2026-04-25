<template>
  <div class="points-mall-page">
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">🛒 积分商城</h1>
        <p class="page-subtitle">用积分兑换心仪的宠物好物</p>
      </div>
      
      <div class="user-points-card">
        <div class="points-icon">⭐</div>
        <div class="points-info">
          <span class="points-value">{{ checkInStatus?.current_points || 0 }}</span>
          <span class="points-label">当前积分</span>
        </div>
        <button class="btn-check-in" @click="goProfile">
          去签到
        </button>
      </div>
    </div>
    
    <div class="category-filters">
      <button 
        v-for="category in categories" 
        :key="category.value"
        class="category-btn"
        :class="{ active: selectedCategory === category.value }"
        @click="filterByCategory(category.value)"
      >
        {{ category.label }}
      </button>
    </div>
    
    <div class="products-grid">
      <div 
        v-for="product in products" 
        :key="product.id" 
        class="product-card"
        @click="showProductDetail(product)"
      >
        <div class="product-image">
          <img :src="product.image_url" :alt="product.name" class="product-img" />
          <div class="product-badge" v-if="product.is_featured">推荐</div>
          <div class="product-stock" :class="{ 'out-of-stock': product.stock <= 0 }">
            {{ product.stock > 0 ? `库存: ${product.stock}` : '已售罄' }}
          </div>
        </div>
        <div class="product-info">
          <h3 class="product-name">{{ product.name }}</h3>
          <p class="product-desc" v-if="product.description">{{ product.description }}</p>
          <div class="product-footer">
            <div class="points-price">
              <span class="points-icon">⭐</span>
              <span class="points">{{ product.points_price }}</span>
            </div>
            <button 
              class="btn-exchange" 
              :disabled="product.stock <= 0"
              @click.stop="handleExchange(product)"
            >
              立即兑换
            </button>
          </div>
        </div>
      </div>
      
      <div v-if="loading" class="loading-skeleton" v-for="i in 8" :key="`skeleton-${i}`">
        <div class="skeleton-image"></div>
        <div class="skeleton-info">
          <div class="skeleton-line short"></div>
          <div class="skeleton-line medium"></div>
          <div class="skeleton-line short"></div>
        </div>
      </div>
    </div>
    
    <div v-if="!loading && products.length === 0" class="empty-state">
      <div class="empty-icon">📦</div>
      <p class="empty-text">暂无积分商品</p>
    </div>
    
    <div 
      v-if="showExchangeModal" 
      class="modal-overlay"
      @click.self="closeModal"
    >
      <div class="modal-content">
        <div class="modal-header">
          <h3 class="modal-title">确认兑换</h3>
          <button class="modal-close" @click="closeModal">×</button>
        </div>
        
        <div class="modal-body" v-if="selectedProduct">
          <div class="product-preview">
            <img :src="selectedProduct.image_url" :alt="selectedProduct.name" class="preview-img" />
            <div class="preview-info">
              <h4 class="preview-name">{{ selectedProduct.name }}</h4>
              <p class="preview-desc">{{ selectedProduct.description }}</p>
              <div class="preview-points">
                <span class="points-icon">⭐</span>
                <span class="points">{{ selectedProduct.points_price }}</span>
                <span class="points-label">积分</span>
              </div>
            </div>
          </div>
          
          <div class="exchange-form">
            <div class="form-group">
              <label class="form-label">兑换数量</label>
              <div class="quantity-selector">
                <button class="quantity-btn" @click="decreaseQuantity" :disabled="quantity <= 1">-</button>
                <span class="quantity-value">{{ quantity }}</span>
                <button class="quantity-btn" @click="increaseQuantity" :disabled="quantity >= selectedProduct.stock">+</button>
              </div>
            </div>
            
            <div class="form-group">
              <label class="form-label">联系人姓名 <span class="required">*</span></label>
              <input 
                type="text" 
                v-model="exchangeForm.contact_name" 
                class="form-input"
                placeholder="请输入联系人姓名"
              />
            </div>
            
            <div class="form-group">
              <label class="form-label">联系电话 <span class="required">*</span></label>
              <input 
                type="tel" 
                v-model="exchangeForm.contact_phone" 
                class="form-input"
                placeholder="请输入联系电话"
                maxlength="11"
              />
            </div>
            
            <div class="form-group">
              <label class="form-label">收货地址 <span class="required">*</span></label>
              <textarea 
                v-model="exchangeForm.address" 
                class="form-textarea"
                placeholder="请输入详细收货地址"
                rows="3"
              ></textarea>
            </div>
            
            <div class="points-summary">
              <div class="summary-row">
                <span>商品单价</span>
                <span>{{ selectedProduct.points_price }} 积分</span>
              </div>
              <div class="summary-row">
                <span>兑换数量</span>
                <span>{{ quantity }} 件</span>
              </div>
              <div class="summary-row total">
                <span>所需积分</span>
                <span class="total-points">{{ totalPoints }} 积分</span>
              </div>
              <div class="summary-row">
                <span>当前积分</span>
                <span :class="{ 'insufficient': (checkInStatus?.current_points || 0) < totalPoints }">
                  {{ checkInStatus?.current_points || 0 }} 积分
                </span>
              </div>
            </div>
          </div>
        </div>
        
        <div class="modal-footer">
          <button class="btn-cancel" @click="closeModal">取消</button>
          <button 
            class="btn-confirm" 
            @click="confirmExchange"
            :disabled="exchanging || !canExchange"
          >
            <span v-if="exchanging">兑换中...</span>
            <span v-else>确认兑换</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { 
  getPointsProducts, 
  exchangeProduct,
  getCheckInStatus 
} from '@/api/points'
import type { PointsProduct, CheckInStatus, ExchangeParams } from '@/types'

const router = useRouter()
const userStore = useUserStore()

const products = ref<PointsProduct[]>([])
const loading = ref(false)
const selectedCategory = ref<string | null>(null)
const checkInStatus = ref<CheckInStatus | null>(null)

const showExchangeModal = ref(false)
const selectedProduct = ref<PointsProduct | null>(null)
const quantity = ref(1)
const exchanging = ref(false)

const exchangeForm = ref<ExchangeParams>({
  product_id: 0,
  quantity: 1,
  contact_name: '',
  contact_phone: '',
  address: '',
  remark: ''
})

const categories = [
  { value: null, label: '全部' },
  { value: 'accessories', label: '配饰' },
  { value: 'food', label: '食品' },
  { value: 'toys', label: '玩具' },
  { value: 'grooming', label: '护理' },
  { value: 'furniture', label: '家居' }
]

const totalPoints = computed(() => {
  if (!selectedProduct.value) return 0
  return selectedProduct.value.points_price * quantity.value
})

const canExchange = computed(() => {
  if (!selectedProduct.value) return false
  if (!exchangeForm.value.contact_name?.trim()) return false
  if (!exchangeForm.value.contact_phone?.trim()) return false
  if (!exchangeForm.value.address?.trim()) return false
  if ((checkInStatus?.current_points || 0) < totalPoints.value) return false
  return true
})

const fetchCheckInStatus = async () => {
  try {
    const status = await getCheckInStatus()
    checkInStatus.value = status
  } catch (error) {
    console.error('Failed to fetch check-in status:', error)
  }
}

const fetchProducts = async () => {
  loading.value = true
  try {
    const data = await getPointsProducts({
      category: selectedCategory.value || undefined,
      page: 1,
      page_size: 20
    })
    products.value = data || []
  } catch (error) {
    console.error('Failed to fetch points products:', error)
    products.value = []
  } finally {
    loading.value = false
  }
}

const filterByCategory = (category: string | null) => {
  selectedCategory.value = category
  fetchProducts()
}

const showProductDetail = (product: PointsProduct) => {
  selectedProduct.value = product
  quantity.value = 1
  exchangeForm.value = {
    product_id: product.id,
    quantity: 1,
    contact_name: '',
    contact_phone: '',
    address: '',
    remark: ''
  }
  showExchangeModal.value = true
}

const closeModal = () => {
  showExchangeModal.value = false
  selectedProduct.value = null
  quantity.value = 1
}

const decreaseQuantity = () => {
  if (quantity.value > 1) {
    quantity.value--
    exchangeForm.value.quantity = quantity.value
  }
}

const increaseQuantity = () => {
  if (selectedProduct.value && quantity.value < selectedProduct.value.stock) {
    quantity.value++
    exchangeForm.value.quantity = quantity.value
  }
}

const handleExchange = (product: PointsProduct) => {
  showProductDetail(product)
}

const confirmExchange = async () => {
  if (!selectedProduct.value || exchanging.value) return
  
  exchanging.value = true
  try {
    const result = await exchangeProduct({
      product_id: selectedProduct.value.id,
      quantity: quantity.value,
      contact_name: exchangeForm.value.contact_name,
      contact_phone: exchangeForm.value.contact_phone,
      address: exchangeForm.value.address,
      remark: exchangeForm.value.remark
    })
    
    alert(`兑换成功！订单号: ${result.order_no}`)
    
    await fetchCheckInStatus()
    await fetchProducts()
    closeModal()
    
  } catch (error: any) {
    console.error('Exchange failed:', error)
    alert(`兑换失败: ${error.message || '请稍后重试'}`)
  } finally {
    exchanging.value = false
  }
}

const goProfile = () => {
  router.push('/profile')
}

onMounted(() => {
  fetchCheckInStatus()
  fetchProducts()
})
</script>

<style scoped>
.points-mall-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #fffaf0 0%, #fff8e6 50%, #ffe4b5 100%);
  padding: 20px;
}

.page-header {
  max-width: 1200px;
  margin: 0 auto 30px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 20px;
}

.header-content {
  flex: 1;
}

.page-title {
  font-size: 2rem;
  color: #5c3a21;
  margin: 0 0 8px 0;
  font-weight: bold;
}

.page-subtitle {
  font-size: 1rem;
  color: #8b7355;
  margin: 0;
}

.user-points-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px 25px;
  background: linear-gradient(135deg, #fff8e6 0%, #fffaf0 50%, #ffe4b5 100%);
  border-radius: 15px;
  border: 2px solid #f5deb3;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
}

.points-icon {
  font-size: 2rem;
}

.points-info {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.points-value {
  font-size: 1.8rem;
  font-weight: bold;
  color: #ff8c00;
}

.points-label {
  font-size: 0.85rem;
  color: #8b7355;
}

.btn-check-in {
  padding: 10px 20px;
  font-size: 0.9rem;
  font-weight: 600;
  color: white;
  background: linear-gradient(135deg, #ff8c00 0%, #ff6b35 100%);
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-check-in:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(255, 140, 0, 0.4);
}

.category-filters {
  max-width: 1200px;
  margin: 0 auto 25px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.category-btn {
  padding: 8px 18px;
  font-size: 0.9rem;
  color: #5c3a21;
  background: white;
  border: 2px solid #f5deb3;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.category-btn:hover {
  border-color: #87ceeb;
}

.category-btn.active {
  color: white;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border-color: #87ceeb;
}

.products-grid {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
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
  position: relative;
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

.product-badge {
  position: absolute;
  top: 12px;
  left: 12px;
  padding: 4px 12px;
  font-size: 0.75rem;
  font-weight: 600;
  color: white;
  background: linear-gradient(135deg, #ff6b6b 0%, #ff8c00 100%);
  border-radius: 10px;
}

.product-stock {
  position: absolute;
  bottom: 12px;
  right: 12px;
  padding: 4px 10px;
  font-size: 0.75rem;
  color: white;
  background: rgba(0, 0, 0, 0.6);
  border-radius: 8px;
}

.product-stock.out-of-stock {
  background: rgba(255, 107, 107, 0.9);
}

.product-info {
  padding: 15px;
}

.product-name {
  font-size: 1rem;
  font-weight: 600;
  color: #5c3a21;
  margin: 0 0 6px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.product-desc {
  font-size: 0.85rem;
  color: #8b7355;
  margin: 0 0 12px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.product-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.points-price {
  display: flex;
  align-items: center;
  gap: 4px;
}

.points-price .points-icon {
  font-size: 1.1rem;
}

.points-price .points {
  font-size: 1.3rem;
  font-weight: bold;
  color: #ff8c00;
}

.btn-exchange {
  padding: 8px 16px;
  font-size: 0.85rem;
  font-weight: 600;
  color: white;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-exchange:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(135, 206, 235, 0.4);
}

.btn-exchange:disabled {
  opacity: 0.5;
  cursor: not-allowed;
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
  padding: 15px;
}

.skeleton-line {
  height: 14px;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 7px;
  margin-bottom: 10px;
}

.skeleton-line.short {
  width: 60%;
}

.skeleton-line.medium {
  width: 80%;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.empty-state {
  max-width: 400px;
  margin: 60px auto;
  text-align: center;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 15px;
}

.empty-text {
  font-size: 1.1rem;
  color: #8b7355;
  margin: 0;
}

.modal-overlay {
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

.modal-content {
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
  background: white;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 25px;
  border-bottom: 2px solid #f5deb3;
}

.modal-title {
  font-size: 1.25rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0;
}

.modal-close {
  width: 32px;
  height: 32px;
  font-size: 1.5rem;
  color: #8b7355;
  background: none;
  border: none;
  cursor: pointer;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.modal-close:hover {
  background: #f5deb3;
}

.modal-body {
  padding: 20px 25px;
}

.product-preview {
  display: flex;
  gap: 15px;
  padding: 15px;
  background: #fffaf0;
  border-radius: 12px;
  margin-bottom: 20px;
}

.preview-img {
  width: 100px;
  height: 100px;
  object-fit: cover;
  border-radius: 10px;
}

.preview-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.preview-name {
  font-size: 1rem;
  font-weight: 600;
  color: #5c3a21;
  margin: 0;
}

.preview-desc {
  font-size: 0.85rem;
  color: #8b7355;
  margin: 0;
  flex: 1;
}

.preview-points {
  display: flex;
  align-items: center;
  gap: 5px;
}

.preview-points .points-icon {
  font-size: 1rem;
}

.preview-points .points {
  font-size: 1.4rem;
  font-weight: bold;
  color: #ff8c00;
}

.preview-points .points-label {
  font-size: 0.85rem;
  color: #8b7355;
}

.exchange-form {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 0.9rem;
  font-weight: 600;
  color: #5c3a21;
}

.required {
  color: #ff6b6b;
}

.form-input {
  padding: 12px 16px;
  font-size: 1rem;
  border: 2px solid #f5deb3;
  border-radius: 10px;
  outline: none;
  transition: all 0.3s ease;
  font-family: inherit;
}

.form-input:focus {
  border-color: #87ceeb;
}

.form-textarea {
  padding: 12px 16px;
  font-size: 1rem;
  border: 2px solid #f5deb3;
  border-radius: 10px;
  outline: none;
  transition: all 0.3s ease;
  font-family: inherit;
  resize: vertical;
}

.form-textarea:focus {
  border-color: #87ceeb;
}

.quantity-selector {
  display: flex;
  align-items: center;
  gap: 15px;
}

.quantity-btn {
  width: 36px;
  height: 36px;
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
  background: #fffaf0;
  border: 2px solid #f5deb3;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.quantity-btn:hover:not(:disabled) {
  border-color: #87ceeb;
  background: #fff8e6;
}

.quantity-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.quantity-value {
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
  min-width: 40px;
  text-align: center;
}

.points-summary {
  background: #fffaf0;
  border-radius: 12px;
  padding: 15px;
  margin-top: 10px;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  font-size: 0.95rem;
  color: #5c3a21;
}

.summary-row.total {
  margin-top: 5px;
  padding-top: 10px;
  border-top: 1px dashed #f5deb3;
  font-weight: 600;
}

.total-points {
  font-size: 1.1rem;
  color: #ff8c00;
}

.insufficient {
  color: #ff6b6b;
  font-weight: 600;
}

.modal-footer {
  display: flex;
  gap: 15px;
  padding: 20px 25px;
  border-top: 2px solid #f5deb3;
}

.btn-cancel, .btn-confirm {
  flex: 1;
  padding: 12px;
  font-size: 1rem;
  font-weight: 600;
  border: none;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-cancel {
  color: #5c3a21;
  background: #f5deb3;
}

.btn-cancel:hover {
  background: #ffe4b5;
}

.btn-confirm {
  color: white;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
}

.btn-confirm:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(135, 206, 235, 0.4);
}

.btn-confirm:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    text-align: center;
  }
  
  .category-filters {
    justify-content: center;
  }
  
  .products-grid {
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 15px;
  }
  
  .modal-overlay {
    padding: 10px;
  }
}
</style>
