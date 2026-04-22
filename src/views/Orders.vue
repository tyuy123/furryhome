<template>
  <div class="orders-page">
    <div class="page-header">
      <h1 class="page-title">📦 我的订单</h1>
      <p class="page-subtitle">查看你的所有订单</p>
    </div>
    
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>
    
    <div v-else-if="orders.length === 0" class="empty-state">
      <div class="empty-icon">📭</div>
      <p class="empty-text">暂无订单</p>
      <p class="empty-hint">快去选购商品吧！</p>
      <button class="btn-go-shop" @click="goProducts">去逛逛</button>
    </div>
    
    <div v-else class="orders-list">
      <div v-for="order in orders" :key="order.id" class="order-card">
        <div class="order-header">
          <div class="order-info">
            <span class="order-no">订单号：{{ order.order_no }}</span>
            <span class="order-date">{{ formatDate(order.created_at) }}</span>
          </div>
          <span :class="['status-badge', `status-${order.status}`]">
            {{ getStatusText(order.status) }}
          </span>
        </div>
        
        <div class="order-items">
          <div class="order-item">
            <div class="item-image">
              <img :src="order.product_image" :alt="order.product_name" class="item-img" />
            </div>
            <div class="item-info">
              <h3 class="item-name">{{ order.product_name }}</h3>
              <p class="item-price">¥{{ formatPrice(order.product_price) }} × {{ order.quantity }}</p>
            </div>
          </div>
        </div>
        
        <div class="order-footer">
          <div class="order-amount">
            <span>订单金额：</span>
            <span class="amount-price">¥{{ formatPrice(order.total_amount) }}</span>
          </div>
          <div class="order-actions">
            <button 
              v-if="order.status === 'pending'" 
              class="btn-action btn-pay"
              @click="handlePay(order.id)"
            >
              去支付
            </button>
            <button 
              v-if="order.status === 'pending'" 
              class="btn-action btn-cancel"
              @click="handleCancel(order.id)"
            >
              取消订单
            </button>
            <button 
              v-if="order.status === 'shipped'" 
              class="btn-action btn-confirm"
              @click="handleConfirm(order.id)"
            >
              确认收货
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getOrders, payOrder, cancelOrder, confirmOrder } from '@/api/order'
import { getImageUrl, formatPrice, formatDate, getOrderStatusText } from '@/utils'

const router = useRouter()

const orders = ref([])
const loading = ref(false)

const fetchOrders = async () => {
  loading.value = true
  try {
    const data = await getOrders()
    orders.value = (data || []).map(order => ({
      ...order,
      product_image: getImageUrl(order.product_image)
    }))
  } catch (error) {
    console.error('Failed to fetch orders:', error)
    orders.value = []
  } finally {
    loading.value = false
  }
}

const goProducts = () => {
  router.push('/products')
}

const getStatusText = (status) => {
  return getOrderStatusText(status)
}

const handlePay = async (orderId) => {
  if (!confirm('确认支付该订单？')) return
  
  try {
    await payOrder(orderId)
    alert('支付成功！')
    fetchOrders()
  } catch (error) {
    console.error('Payment failed:', error)
    alert('支付失败，请重试')
  }
}

const handleCancel = async (orderId) => {
  if (!confirm('确认取消该订单？')) return
  
  try {
    await cancelOrder(orderId)
    alert('订单已取消')
    fetchOrders()
  } catch (error) {
    console.error('Cancel failed:', error)
    alert('取消失败，请重试')
  }
}

const handleConfirm = async (orderId) => {
  if (!confirm('确认已收到货物？')) return
  
  try {
    await confirmOrder(orderId)
    alert('确认收货成功！')
    fetchOrders()
  } catch (error) {
    console.error('Confirm failed:', error)
    alert('确认失败，请重试')
  }
}

onMounted(() => {
  fetchOrders()
})
</script>

<style scoped>
.orders-page {
  max-width: 900px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  margin-bottom: 30px;
}

.page-title {
  font-size: 2rem;
  color: #5c3a21;
  margin: 0 0 10px 0;
  font-weight: bold;
}

.page-subtitle {
  font-size: 1rem;
  color: #8b7355;
  margin: 0;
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

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 15px;
}

.empty-icon {
  font-size: 5rem;
}

.empty-text {
  font-size: 1.5rem;
  color: #5c3a21;
  font-weight: bold;
  margin: 0;
}

.empty-hint {
  font-size: 1.1rem;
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

.orders-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.order-card {
  background: #fffaf0;
  border-radius: 20px;
  overflow: hidden;
  border: 2px solid #f5deb3;
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: #fef9f0;
  border-bottom: 1px solid #f5deb3;
}

.order-info {
  display: flex;
  gap: 20px;
}

.order-no {
  font-size: 0.95rem;
  color: #5c3a21;
  font-weight: 600;
}

.order-date {
  font-size: 0.9rem;
  color: #8b7355;
}

.status-badge {
  padding: 6px 15px;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
}

.status-pending {
  background: #fff3e0;
  color: #f57c00;
}

.status-paid {
  background: #e8f5e9;
  color: #43a047;
}

.status-shipped {
  background: #e3f2fd;
  color: #1976d2;
}

.status-completed {
  background: #fce4ec;
  color: #c2185b;
}

.status-cancelled {
  background: #fafafa;
  color: #757575;
}

.order-items {
  padding: 15px 20px;
}

.order-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.item-image {
  width: 80px;
  height: 80px;
  border-radius: 12px;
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
  font-size: 1.05rem;
  color: #5c3a21;
  margin: 0 0 8px 0;
  font-weight: 600;
}

.item-price {
  font-size: 1rem;
  color: #8b7355;
  margin: 0;
}

.order-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: #fef9f0;
  border-top: 1px solid #f5deb3;
}

.order-amount {
  font-size: 1rem;
  color: #5c3a21;
}

.amount-price {
  font-size: 1.2rem;
  color: #ff6b6b;
  font-weight: bold;
}

.order-actions {
  display: flex;
  gap: 10px;
}

.btn-action {
  padding: 8px 20px;
  font-size: 0.9rem;
  font-weight: 600;
  border: none;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-pay {
  background: linear-gradient(135deg, #ff6b6b 0%, #e55555 100%);
  color: white;
}

.btn-pay:hover {
  transform: translateY(-1px);
  box-shadow: 0 3px 10px rgba(255, 107, 107, 0.4);
}

.btn-cancel {
  background: #f5deb3;
  color: #5c3a21;
}

.btn-cancel:hover {
  background: #e6d5b8;
}

.btn-confirm {
  background: linear-gradient(135deg, #87ceeb 0%, #4682b4 100%);
  color: white;
}

.btn-confirm:hover {
  transform: translateY(-1px);
  box-shadow: 0 3px 10px rgba(135, 206, 235, 0.4);
}

@media (max-width: 600px) {
  .order-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .order-info {
    flex-wrap: wrap;
    gap: 10px;
  }
  
  .order-footer {
    flex-direction: column;
    gap: 15px;
  }
  
  .order-actions {
    width: 100%;
  }
  
  .btn-action {
    flex: 1;
    text-align: center;
  }
}
</style>
