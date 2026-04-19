<template>
  <div class="orders-modal">
    <div class="orders-content">
      <div class="orders-header">
        <h2 class="orders-title">📋 我的订单</h2>
        <button class="close-btn" @click="$emit('close')">✕</button>
      </div>
      
      <div v-if="!isLoggedIn" class="login-required">
        <div class="login-icon">🔒</div>
        <p class="login-text">请先登录查看订单</p>
        <button class="btn-login" @click="handleGoLogin">去登录</button>
      </div>
      
      <div v-else class="orders-body">
        <div class="order-tabs">
          <button 
            v-for="tab in tabs" 
            :key="tab.value"
            class="tab-btn"
            :class="{ active: activeTab === tab.value }"
            @click="activeTab = tab.value"
          >
            {{ tab.label }}
          </button>
        </div>
        
        <div v-if="loading" class="loading-state">
          <div class="loading-spinner"></div>
          <p class="loading-text">加载中...</p>
        </div>
        
        <div v-else-if="filteredOrders.length === 0" class="empty-state">
          <div class="empty-icon">📦</div>
          <p class="empty-text">{{ emptyText }}</p>
        </div>
        
        <div v-else class="orders-list">
          <div v-for="order in filteredOrders" :key="order.id" class="order-card">
            <div class="order-header">
              <span class="order-no">订单号：{{ order.order_no }}</span>
              <span class="order-status" :class="order.status">{{ getStatusText(order.status) }}</span>
            </div>
            
            <div class="order-content">
              <div class="product-image">
                <img :src="order.product_image || defaultImage" :alt="order.product_name" class="product-img" />
              </div>
              <div class="product-info">
                <h3 class="product-name">{{ order.product_name }}</h3>
                <p class="product-detail">
                  数量：{{ order.quantity }} 件
                  <span class="product-price">${{ order.product_price }}</span>
                </p>
              </div>
              <div class="order-amount">
                <span class="amount-label">订单金额</span>
                <span class="amount-value">${{ order.total_amount }}</span>
              </div>
            </div>
            
            <div class="order-info">
              <div class="info-row">
                <span class="info-label">收货人：</span>
                <span class="info-value">{{ order.receiver_name || '-' }}</span>
              </div>
              <div class="info-row">
                <span class="info-label">联系电话：</span>
                <span class="info-value">{{ order.receiver_phone || '-' }}</span>
              </div>
              <div class="info-row" v-if="order.receiver_address">
                <span class="info-label">收货地址：</span>
                <span class="info-value">{{ order.receiver_address }}</span>
              </div>
              <div class="info-row">
                <span class="info-label">下单时间：</span>
                <span class="info-value">{{ formatDate(order.created_at) }}</span>
              </div>
            </div>
            
            <div class="order-actions">
              <button 
                v-if="order.status === 'pending'"
                class="action-btn pay"
                @click="handlePay(order)"
              >
                去支付
              </button>
              <button 
                v-if="order.status === 'pending'"
                class="action-btn cancel"
                @click="handleCancel(order)"
              >
                取消订单
              </button>
              <button 
                v-if="order.status === 'shipped'"
                class="action-btn confirm"
                @click="handleConfirm(order)"
              >
                确认收货
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'

const props = defineProps({
  isLoggedIn: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close', 'goLogin'])

const loading = ref(false)
const orders = ref([])
const activeTab = ref('all')

const defaultImage = 'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><rect fill="%23f5deb3" width="100" height="100"/><text x="50" y="60" font-size="30" text-anchor="middle" fill="%238b7355">🐾</text></svg>'

const tabs = [
  { label: '全部', value: 'all' },
  { label: '待付款', value: 'pending' },
  { label: '待发货', value: 'paid' },
  { label: '待收货', value: 'shipped' },
  { label: '已完成', value: 'completed' }
]

const statusMap = {
  pending: '待付款',
  paid: '待发货',
  shipped: '待收货',
  completed: '已完成',
  cancelled: '已取消'
}

const filteredOrders = computed(() => {
  if (activeTab.value === 'all') {
    return orders.value
  }
  return orders.value.filter(order => order.status === activeTab.value)
})

const emptyText = computed(() => {
  if (activeTab.value === 'all') {
    return '暂无订单'
  }
  const tab = tabs.find(t => t.value === activeTab.value)
  return `暂无${tab?.label || ''}订单`
})

const getToken = () => {
  return localStorage.getItem('token')
}

const getStatusText = (status) => {
  return statusMap[status] || status
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadOrders = async () => {
  if (!props.isLoggedIn) return
  
  const token = getToken()
  if (!token) return
  
  loading.value = true
  try {
    const response = await fetch('/api/orders/my/list', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (response.ok) {
      orders.value = await response.json()
    }
  } catch (error) {
    console.error('Load orders error:', error)
  } finally {
    loading.value = false
  }
}

const handleGoLogin = () => {
  emit('goLogin')
  emit('close')
}

const handlePay = async (order) => {
  const token = getToken()
  if (!token) {
    alert('请先登录')
    return
  }
  
  if (!confirm('确定要支付该订单吗？')) {
    return
  }
  
  try {
    const response = await fetch(`/api/orders/my/${order.id}/pay`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (response.ok) {
      alert('支付成功！')
      loadOrders()
    } else {
      const error = await response.json().catch(() => ({}))
      alert(error.detail || '支付失败')
    }
  } catch (error) {
    console.error('Pay order error:', error)
    alert('支付失败，请稍后重试')
  }
}

const handleCancel = async (order) => {
  const token = getToken()
  if (!token) {
    alert('请先登录')
    return
  }
  
  if (!confirm('确定要取消该订单吗？')) {
    return
  }
  
  try {
    const response = await fetch(`/api/orders/my/${order.id}/cancel`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (response.ok) {
      alert('订单已取消')
      loadOrders()
    } else {
      const error = await response.json().catch(() => ({}))
      alert(error.detail || '取消失败')
    }
  } catch (error) {
    console.error('Cancel order error:', error)
    alert('取消失败，请稍后重试')
  }
}

const handleConfirm = async (order) => {
  const token = getToken()
  if (!token) {
    alert('请先登录')
    return
  }
  
  if (!confirm('确定已收到商品吗？')) {
    return
  }
  
  try {
    const response = await fetch(`/api/orders/my/${order.id}/confirm`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (response.ok) {
      alert('确认收货成功！')
      loadOrders()
    } else {
      const error = await response.json().catch(() => ({}))
      alert(error.detail || '确认失败')
    }
  } catch (error) {
    console.error('Confirm order error:', error)
    alert('确认失败，请稍后重试')
  }
}

watch(() => props.isLoggedIn, (newVal) => {
  if (newVal) {
    loadOrders()
  }
})

onMounted(() => {
  if (props.isLoggedIn) {
    loadOrders()
  }
})
</script>

<style scoped>
.orders-modal {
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

.orders-content {
  position: relative;
  background: #fffaf0;
  border-radius: 25px;
  width: 100%;
  max-width: 600px;
  max-height: 85vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.2);
  border: 3px solid #f5deb3;
}

.orders-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 25px;
  border-bottom: 2px solid #f5deb3;
  flex-shrink: 0;
}

.orders-title {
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

.orders-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.order-tabs {
  display: flex;
  gap: 5px;
  padding: 15px 20px;
  border-bottom: 2px solid #f5deb3;
  flex-shrink: 0;
  flex-wrap: wrap;
}

.tab-btn {
  padding: 8px 16px;
  font-size: 0.9rem;
  color: #8b7355;
  background-color: #f5deb3;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  flex-shrink: 0;
}

.tab-btn:hover {
  background-color: #e6d5b8;
}

.tab-btn.active {
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  color: #5c3a21;
  font-weight: bold;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 50px 20px;
  gap: 15px;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #f5deb3;
  border-top-color: #add8e6;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-text {
  font-size: 1rem;
  color: #8b7355;
  margin: 0;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 50px 20px;
  gap: 15px;
}

.empty-icon {
  font-size: 3rem;
  opacity: 0.5;
}

.empty-text {
  font-size: 1rem;
  color: #8b7355;
  margin: 0;
}

.orders-list {
  flex: 1;
  overflow-y: auto;
  padding: 15px 20px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.order-card {
  background: white;
  border-radius: 15px;
  overflow: hidden;
  border: 2px solid #f5deb3;
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 15px;
  background-color: #fffaf0;
  border-bottom: 1px solid #f5deb3;
}

.order-no {
  font-size: 0.9rem;
  color: #8b7355;
}

.order-status {
  padding: 4px 12px;
  font-size: 0.85rem;
  border-radius: 15px;
  font-weight: bold;
}

.order-status.pending {
  background-color: #fff3e0;
  color: #ff9800;
}

.order-status.paid {
  background-color: #e3f2fd;
  color: #2196f3;
}

.order-status.shipped {
  background-color: #e8f5e9;
  color: #4caf50;
}

.order-status.completed {
  background-color: #f5f5f5;
  color: #9e9e9e;
}

.order-status.cancelled {
  background-color: #ffebee;
  color: #f44336;
}

.order-content {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px;
}

.product-image {
  width: 70px;
  height: 70px;
  border-radius: 12px;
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
  font-size: 1rem;
  color: #5c3a21;
  margin: 0 0 8px 0;
  font-weight: bold;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.product-detail {
  font-size: 0.9rem;
  color: #8b7355;
  display: flex;
  align-items: center;
  gap: 15px;
}

.product-price {
  color: #ff6b6b;
  font-weight: bold;
}

.order-amount {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 5px;
  flex-shrink: 0;
}

.amount-label {
  font-size: 0.85rem;
  color: #8b7355;
}

.amount-value {
  font-size: 1.2rem;
  color: #ff6b6b;
  font-weight: bold;
}

.order-info {
  padding: 10px 15px;
  background-color: #fffaf0;
  border-top: 1px solid #f5deb3;
  border-bottom: 1px solid #f5deb3;
}

.info-row {
  display: flex;
  align-items: flex-start;
  padding: 4px 0;
  font-size: 0.85rem;
}

.info-label {
  color: #8b7355;
  flex-shrink: 0;
}

.info-value {
  color: #5c3a21;
  flex: 1;
}

.order-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding: 12px 15px;
}

.action-btn {
  padding: 8px 18px;
  font-size: 0.9rem;
  font-weight: bold;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn.pay {
  background: linear-gradient(135deg, #ff6b6b 0%, #e55555 100%);
  color: white;
}

.action-btn.pay:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 107, 107, 0.4);
}

.action-btn.cancel {
  background-color: #f5deb3;
  color: #8b7355;
}

.action-btn.cancel:hover {
  background-color: #e6d5b8;
}

.action-btn.confirm {
  background: linear-gradient(135deg, #add8e6 0%, #87ceeb 100%);
  color: #5c3a21;
}

.action-btn.confirm:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(173, 216, 230, 0.4);
}

@media (max-width: 480px) {
  .orders-modal {
    padding: 10px;
  }
  
  .orders-content {
    max-height: 95vh;
    border-radius: 20px;
  }
  
  .orders-header {
    padding: 15px 20px;
  }
  
  .order-tabs {
    padding: 10px 15px;
    gap: 3px;
  }
  
  .tab-btn {
    padding: 6px 12px;
    font-size: 0.85rem;
  }
  
  .order-content {
    flex-wrap: wrap;
  }
  
  .order-amount {
    width: 100%;
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
    padding-top: 10px;
    border-top: 1px solid #f5deb3;
  }
  
  .order-actions {
    flex-direction: column;
  }
  
  .action-btn {
    width: 100%;
    text-align: center;
  }
}
</style>
