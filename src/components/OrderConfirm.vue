<template>
  <div class="order-modal">
    <div class="order-content">
      <div class="order-header">
        <h2 class="order-title">📦 确认订单</h2>
        <button class="close-btn" @click="$emit('close')">✕</button>
      </div>
      
      <div v-if="!isLoggedIn" class="login-required">
        <div class="login-icon">🔒</div>
        <p class="login-text">请先登录再购买</p>
        <button class="btn-login" @click="handleGoLogin">去登录</button>
      </div>
      
      <div v-else class="order-body">
        <div class="section">
          <h3 class="section-title">📍 收货信息</h3>
          <div class="form-group">
            <label class="form-label">收货人姓名</label>
            <input 
              v-model="form.receiver_name" 
              type="text" 
              placeholder="请输入收货人姓名" 
              class="form-input"
            />
          </div>
          <div class="form-row">
            <div class="form-group">
              <label class="form-label">联系电话</label>
              <input 
                v-model="form.receiver_phone" 
                type="tel" 
                placeholder="请输入联系电话" 
                class="form-input"
              />
            </div>
          </div>
          <div class="form-group">
            <label class="form-label">收货地址</label>
            <textarea 
              v-model="form.receiver_address" 
              placeholder="请输入详细收货地址" 
              class="form-textarea"
              rows="3"
            ></textarea>
          </div>
        </div>
        
        <div class="section">
          <h3 class="section-title">🛍️ 商品清单</h3>
          <div class="product-list">
            <div v-for="item in orderItems" :key="item.id" class="product-item">
              <div class="product-image">
                <img :src="item.image" :alt="item.name" class="product-img" />
              </div>
              <div class="product-info">
                <h4 class="product-name">{{ item.name }}</h4>
                <div class="product-detail">
                  <span class="product-price">${{ item.price.toFixed(2) }}</span>
                  <span class="product-qty">× {{ item.quantity }}</span>
                </div>
              </div>
              <span class="item-subtotal">${{ (item.price * item.quantity).toFixed(2) }}</span>
            </div>
          </div>
        </div>
        
        <div class="order-summary">
          <div class="summary-row">
            <span class="summary-label">商品总数</span>
            <span class="summary-value">{{ totalQuantity }} 件</span>
          </div>
          <div class="summary-row total">
            <span class="summary-label">应付金额</span>
            <span class="summary-price">${{ totalAmount.toFixed(2) }}</span>
          </div>
        </div>
        
        <div class="order-footer">
          <button class="btn-cancel" @click="$emit('close')">取消</button>
          <button class="btn-submit" :disabled="loading" @click="handleSubmit">
            <span v-if="loading" class="loading-spinner"></span>
            <span v-else>提交订单</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { useCart } from '../composables/useCart.js'

const props = defineProps({
  isLoggedIn: {
    type: Boolean,
    default: false
  },
  orderItems: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['close', 'goLogin', 'success'])

const { clearCart } = useCart()

const loading = ref(false)

const form = reactive({
  receiver_name: '',
  receiver_phone: '',
  receiver_address: ''
})

const totalQuantity = computed(() => {
  return props.orderItems.reduce((sum, item) => sum + item.quantity, 0)
})

const totalAmount = computed(() => {
  return props.orderItems.reduce((sum, item) => sum + item.price * item.quantity, 0)
})

const handleGoLogin = () => {
  emit('goLogin')
  emit('close')
}

const getToken = () => {
  return localStorage.getItem('token')
}

const handleSubmit = async () => {
  if (!form.receiver_name.trim()) {
    alert('请输入收货人姓名')
    return
  }
  if (!form.receiver_phone.trim()) {
    alert('请输入联系电话')
    return
  }
  if (!form.receiver_address.trim()) {
    alert('请输入收货地址')
    return
  }
  
  const token = getToken()
  if (!token) {
    alert('请先登录')
    emit('goLogin')
    emit('close')
    return
  }
  
  loading.value = true
  
  try {
    for (const item of props.orderItems) {
      const response = await fetch('/api/orders/create', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          product_id: item.id,
          quantity: item.quantity,
          receiver_name: form.receiver_name,
          receiver_phone: form.receiver_phone,
          receiver_address: form.receiver_address
        })
      })
      
      if (!response.ok) {
        const error = await response.json().catch(() => ({}))
        throw new Error(error.detail || `商品 "${item.name}" 下单失败`)
      }
    }
    
    clearCart()
    alert('订单提交成功！')
    emit('success')
    emit('close')
  } catch (error) {
    console.error('Order error:', error)
    alert(error.message || '下单失败，请稍后重试')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.order-modal {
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
  backdrop-filter: blur(4px);
}

.order-content {
  position: relative;
  background: #fffaf0;
  border-radius: 25px;
  width: 100%;
  max-width: 550px;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.2);
  border: 3px solid #f5deb3;
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 25px;
  border-bottom: 2px solid #f5deb3;
  flex-shrink: 0;
}

.order-title {
  font-size: 1.5rem;
  color: #5c3a21;
  margin: 0;
  font-weight: bold;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  color: #8b7355;
  cursor: pointer;
  padding: 5px;
  transition: all 0.3s ease;
}

.close-btn:hover {
  color: #5c3a21;
  transform: scale(1.1);
}

.login-required {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  gap: 15px;
}

.login-icon {
  font-size: 3.5rem;
}

.login-text {
  font-size: 1.2rem;
  color: #5c3a21;
  font-weight: bold;
  margin: 0;
}

.btn-login {
  padding: 12px 35px;
  font-size: 1rem;
  font-weight: bold;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-top: 10px;
}

.btn-login:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(173, 216, 230, 0.4);
}

.order-body {
  flex: 1;
  overflow-y: auto;
  padding: 20px 25px;
}

.section {
  margin-bottom: 25px;
}

.section-title {
  font-size: 1.1rem;
  color: #5c3a21;
  margin: 0 0 15px 0;
  font-weight: bold;
  display: flex;
  align-items: center;
  gap: 8px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 15px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.form-label {
  font-size: 0.95rem;
  color: #5c3a21;
  font-weight: 600;
}

.form-input {
  width: 100%;
  padding: 12px 15px;
  font-size: 0.95rem;
  border: 2px solid #f5deb3;
  border-radius: 10px;
  background-color: #fffaf0;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
  box-sizing: border-box;
}

.form-input:focus {
  border-color: #ffdab9;
  background-color: #fff;
  box-shadow: 0 0 0 3px rgba(255, 218, 185, 0.3);
}

.form-textarea {
  width: 100%;
  padding: 12px 15px;
  font-size: 0.95rem;
  border: 2px solid #f5deb3;
  border-radius: 10px;
  background-color: #fffaf0;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
  box-sizing: border-box;
  resize: vertical;
  font-family: inherit;
}

.form-textarea:focus {
  border-color: #ffdab9;
  background-color: #fff;
  box-shadow: 0 0 0 3px rgba(255, 218, 185, 0.3);
}

.product-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.product-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: white;
  border-radius: 12px;
  border: 2px solid #f5deb3;
}

.product-image {
  width: 60px;
  height: 60px;
  border-radius: 10px;
  overflow: hidden;
  flex-shrink: 0;
  background-color: #f9f5f0;
}

.product-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-info {
  flex: 1;
  min-width: 0;
}

.product-name {
  font-size: 0.95rem;
  color: #5c3a21;
  margin: 0 0 5px 0;
  font-weight: bold;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.product-detail {
  display: flex;
  align-items: center;
  gap: 10px;
}

.product-price {
  font-size: 1rem;
  color: #ff6b6b;
  font-weight: bold;
}

.product-qty {
  font-size: 0.9rem;
  color: #8b7355;
}

.item-subtotal {
  font-size: 1rem;
  color: #5c3a21;
  font-weight: bold;
  flex-shrink: 0;
}

.order-summary {
  background: white;
  border-radius: 12px;
  padding: 15px 20px;
  margin-bottom: 20px;
  border: 2px solid #f5deb3;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
}

.summary-row.total {
  border-top: 2px dashed #f5deb3;
  margin-top: 8px;
  padding-top: 12px;
}

.summary-label {
  font-size: 0.95rem;
  color: #8b7355;
}

.summary-value {
  font-size: 0.95rem;
  color: #5c3a21;
  font-weight: 600;
}

.summary-price {
  font-size: 1.4rem;
  color: #ff6b6b;
  font-weight: bold;
}

.order-footer {
  display: flex;
  gap: 15px;
  padding-top: 10px;
}

.btn-cancel {
  flex: 1;
  padding: 14px;
  font-size: 1rem;
  font-weight: bold;
  color: #8b7355;
  background-color: #f5deb3;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-cancel:hover {
  background-color: #e6d5b8;
}

.btn-submit {
  flex: 1;
  padding: 14px;
  font-size: 1rem;
  font-weight: bold;
  color: white;
  background: linear-gradient(135deg, #ff6b6b 0%, #e55555 100%);
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.btn-submit:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(255, 107, 107, 0.4);
}

.btn-submit:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.loading-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@media (max-width: 480px) {
  .order-modal {
    padding: 10px;
  }
  
  .order-content {
    max-height: 95vh;
    border-radius: 20px;
  }
  
  .order-header {
    padding: 15px 20px;
  }
  
  .order-body {
    padding: 15px 20px;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .order-footer {
    flex-direction: column;
  }
}
</style>
