<template>
  <div class="order-confirm-page">
    <div class="page-header">
      <h1 class="page-title">📋 确认订单</h1>
    </div>
    
    <div v-if="cartStore.cartCount === 0" class="empty-state">
      <div class="empty-icon">🛒</div>
      <p class="empty-text">购物车是空的</p>
      <button class="btn-go-shop" @click="goProducts">去选购</button>
    </div>
    
    <div v-else class="order-content">
      <div class="order-items-section">
        <h2 class="section-title">商品清单</h2>
        <div class="order-items">
          <div v-for="item in cartStore.cartItems" :key="item.id" class="order-item">
            <div class="item-image">
              <img :src="item.image" :alt="item.name" class="item-img" />
            </div>
            <div class="item-info">
              <h3 class="item-name">{{ item.name }}</h3>
              <p class="item-price">¥{{ formatPrice(item.price) }} × {{ item.quantity }}</p>
            </div>
            <div class="item-subtotal">
              ¥{{ formatPrice(item.price * item.quantity) }}
            </div>
          </div>
        </div>
      </div>
      
      <div class="address-section">
        <h2 class="section-title">收货信息</h2>
        <div class="address-form">
          <div class="form-group">
            <label class="form-label">收货人姓名 <span class="required">*</span></label>
            <input 
              v-model="form.receiver_name" 
              type="text" 
              placeholder="请输入收货人姓名" 
              class="form-input"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">联系电话 <span class="required">*</span></label>
            <input 
              v-model="form.receiver_phone" 
              type="text" 
              placeholder="请输入联系电话" 
              class="form-input"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">收货地址 <span class="required">*</span></label>
            <textarea 
              v-model="form.receiver_address" 
              placeholder="请输入详细收货地址" 
              class="form-textarea"
              rows="3"
            ></textarea>
          </div>
        </div>
      </div>
      
      <div class="order-summary">
        <div class="summary-row">
          <span class="summary-label">商品数量：</span>
          <span class="summary-value">{{ cartStore.cartCount }} 件</span>
        </div>
        <div class="summary-row">
          <span class="summary-label">商品金额：</span>
          <span class="summary-value">¥{{ formatPrice(cartStore.cartTotal) }}</span>
        </div>
        <div class="summary-row">
          <span class="summary-label">运费：</span>
          <span class="summary-value">¥0.00</span>
        </div>
        <div class="summary-row total">
          <span class="summary-label">应付金额：</span>
          <span class="summary-value price">¥{{ formatPrice(cartStore.cartTotal) }}</span>
        </div>
      </div>
      
      <div class="order-actions">
        <button class="btn-cancel" @click="goCart">返回购物车</button>
        <button class="btn-submit" @click="handleSubmitOrder" :disabled="submitting || !canSubmit">
          <span v-if="submitting">提交中...</span>
          <span v-else>提交订单</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '@/stores/cart'
import { useUserStore } from '@/stores/user'
import { createOrder } from '@/api/order'
import { formatPrice, validatePhone } from '@/utils'

const router = useRouter()
const cartStore = useCartStore()
const userStore = useUserStore()

const submitting = ref(false)
const form = ref({
  receiver_name: '',
  receiver_phone: '',
  receiver_address: ''
})

const canSubmit = computed(() => {
  return form.value.receiver_name && 
         form.value.receiver_phone && 
         form.value.receiver_address
})

const goProducts = () => {
  router.push('/products')
}

const goCart = () => {
  router.push('/cart')
}

const handleSubmitOrder = async () => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  
  if (!canSubmit.value) {
    alert('请填写完整的收货信息')
    return
  }
  
  if (!validatePhone(form.value.receiver_phone)) {
    alert('请输入正确的手机号码')
    return
  }
  
  submitting.value = true
  
  try {
    if (cartStore.cartItems.length === 1) {
      const item = cartStore.cartItems[0]
      await createOrder({
        product_id: item.id,
        quantity: item.quantity,
        receiver_name: form.value.receiver_name,
        receiver_phone: form.value.receiver_phone,
        receiver_address: form.value.receiver_address
      })
    } else {
      const firstItem = cartStore.cartItems[0]
      await createOrder({
        product_id: firstItem.id,
        quantity: firstItem.quantity,
        receiver_name: form.value.receiver_name,
        receiver_phone: form.value.receiver_phone,
        receiver_address: form.value.receiver_address
      })
    }
    
    cartStore.clearCart()
    alert('订单提交成功！')
    router.push('/orders')
  } catch (error) {
    console.error('Submit order failed:', error)
    alert('订单提交失败，请重试')
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.order-confirm-page {
  max-width: 900px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  margin-bottom: 30px;
}

.page-title {
  font-size: 1.8rem;
  color: #5c3a21;
  margin: 0;
  font-weight: bold;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 20px;
}

.empty-icon {
  font-size: 5rem;
}

.empty-text {
  font-size: 1.3rem;
  color: #8b7355;
  margin: 0;
}

.btn-go-shop {
  padding: 15px 40px;
  font-size: 1.1rem;
  font-weight: bold;
  color: #5c3a21;
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  border: none;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-top: 20px;
}

.btn-go-shop:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(173, 216, 230, 0.4);
}

.order-content {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.order-items-section,
.address-section {
  background: #fffaf0;
  border-radius: 20px;
  padding: 25px;
  border: 2px solid #f5deb3;
}

.section-title {
  font-size: 1.2rem;
  color: #5c3a21;
  margin: 0 0 20px 0;
  font-weight: bold;
}

.order-items {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.order-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: white;
  border-radius: 12px;
}

.item-image {
  width: 70px;
  height: 70px;
  border-radius: 10px;
  overflow: hidden;
  flex-shrink: 0;
  background-color: #f9f5f0;
}

.item-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.item-info {
  flex: 1;
  min-width: 0;
}

.item-name {
  font-size: 1rem;
  color: #5c3a21;
  margin: 0 0 5px 0;
  font-weight: 600;
}

.item-price {
  font-size: 0.95rem;
  color: #8b7355;
  margin: 0;
}

.item-subtotal {
  font-size: 1.1rem;
  font-weight: bold;
  color: #ff6b6b;
  flex-shrink: 0;
}

.address-form {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  font-size: 0.95rem;
  color: #5c3a21;
  font-weight: 600;
}

.required {
  color: #ff6b6b;
}

.form-input {
  padding: 12px 16px;
  font-size: 1rem;
  border: 2px solid #f5deb3;
  border-radius: 10px;
  background-color: white;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
}

.form-input:focus {
  border-color: #87ceeb;
  box-shadow: 0 0 0 3px rgba(135, 206, 235, 0.3);
}

.form-textarea {
  padding: 12px 16px;
  font-size: 1rem;
  border: 2px solid #f5deb3;
  border-radius: 10px;
  background-color: white;
  color: #5c3a21;
  transition: all 0.3s ease;
  outline: none;
  resize: none;
  font-family: inherit;
}

.form-textarea:focus {
  border-color: #87ceeb;
  box-shadow: 0 0 0 3px rgba(135, 206, 235, 0.3);
}

.order-summary {
  background: #fffaf0;
  border-radius: 20px;
  padding: 25px;
  border: 2px solid #ffe4b5;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px dashed #f5deb3;
}

.summary-row:last-of-type {
  border-bottom: none;
}

.summary-row.total {
  padding: 20px 0 0 0;
  margin-top: 10px;
  border-top: 2px solid #ffe4b5;
}

.summary-label {
  font-size: 1rem;
  color: #8b7355;
}

.summary-value {
  font-size: 1rem;
  font-weight: bold;
  color: #5c3a21;
}

.summary-value.price {
  font-size: 1.5rem;
  color: #ff6b6b;
}

.order-actions {
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  margin-top: 10px;
}

.btn-cancel,
.btn-submit {
  padding: 14px 35px;
  font-size: 1.05rem;
  font-weight: bold;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-cancel {
  background-color: #f5deb3;
  color: #5c3a21;
}

.btn-cancel:hover {
  background-color: #e6d5b8;
}

.btn-submit {
  background: linear-gradient(135deg, #ff6b6b 0%, #e55555 100%);
  color: white;
}

.btn-submit:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(255, 107, 107, 0.4);
}

.btn-submit:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 600px) {
  .order-item {
    flex-wrap: wrap;
  }
  
  .item-subtotal {
    width: 100%;
    text-align: right;
    padding-top: 10px;
    border-top: 1px dashed #f5deb3;
  }
  
  .order-actions {
    flex-direction: column;
  }
  
  .btn-cancel,
  .btn-submit {
    width: 100%;
    text-align: center;
  }
}
</style>
