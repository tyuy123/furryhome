<template>
  <div class="orders-page">
    <div class="page-header">
      <h1 class="page-title">📦 我的订单</h1>
      <p class="page-subtitle">查看你的所有订单</p>
    </div>
    
    <div class="filter-tabs">
      <button 
        v-for="tab in filterTabs" 
        :key="tab.value"
        :class="['tab-btn', { active: activeTab === tab.value }]"
        @click="handleTabChange(tab)"
      >
        {{ tab.label }}
      </button>
    </div>
    
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>
    
    <div v-else-if="orders.length === 0" class="empty-state">
      <div class="empty-icon">📭</div>
      <p class="empty-text">暂无订单</p>
      <p class="empty-hint">{{ emptyHint }}</p>
      <button v-if="activeTab === 'all'" class="btn-go-shop" @click="goProducts">去逛逛</button>
    </div>
    
    <div v-else class="orders-list">
      <div v-for="order in orders" :key="order.id" class="order-card">
        <div class="order-header">
          <div class="order-info">
            <span class="order-no">订单号：{{ order.order_no }}</span>
            <span class="order-date">{{ formatDate(order.created_at) }}</span>
          </div>
          <div class="header-right">
            <span :class="['status-badge', `status-${order.status}`]">
              {{ getStatusText(order.status) }}
            </span>
            <span 
              v-if="order.status === 'completed' && !order.is_reviewed" 
              class="review-badge"
            >
              待评价
            </span>
            <span 
              v-if="order.status === 'completed' && order.is_reviewed && !order.has_follow" 
              class="follow-badge"
            >
              可追评
            </span>
          </div>
        </div>
        
        <div class="order-items">
          <div class="order-item">
            <div class="item-image">
              <img :src="order.product_image" :alt="order.product_name" class="item-img" />
            </div>
            <div class="item-info">
              <h3 class="item-name">{{ order.product_name }}</h3>
              <p class="item-price">¥{{ formatPrice(order.product_price) }} × {{ order.quantity }}</p>
              <div v-if="order.is_reviewed" class="review-status">
                <span class="reviewed-tag">已评价</span>
                <span v-if="order.has_follow" class="followed-tag">已追评</span>
              </div>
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
            <button 
              v-if="order.status === 'completed' && !order.is_reviewed" 
              class="btn-action btn-review"
              @click="openReviewModal(order)"
            >
              去评价
            </button>
            <button 
              v-if="order.status === 'completed' && order.is_reviewed && !order.has_follow" 
              class="btn-action btn-follow"
              @click="openFollowModal(order)"
            >
              追评
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <div 
      v-if="showReviewModal" 
      class="modal-overlay"
      @click.self="closeReviewModal"
    >
      <div class="modal-content">
        <div class="modal-header">
          <h3 class="modal-title">发表评价</h3>
          <button class="modal-close" @click="closeReviewModal">×</button>
        </div>
        
        <div class="modal-body">
          <div class="product-preview">
            <img :src="currentOrder?.product_image" :alt="currentOrder?.product_name" class="preview-img" />
            <div class="preview-info">
              <h4 class="preview-name">{{ currentOrder?.product_name }}</h4>
            </div>
          </div>
          
          <div class="form-group">
            <label class="form-label">评分 <span class="required">*</span></label>
            <div class="rating-stars">
              <span 
                v-for="star in 5" 
                :key="star"
                class="star"
                :class="{ 'active': star <= reviewForm.rating, 'hover': star <= hoverStar }"
                @mouseenter="hoverStar = star"
                @mouseleave="hoverStar = 0"
                @click="reviewForm.rating = star"
              >
                ★
              </span>
              <span class="rating-text" v-if="reviewForm.rating > 0">
                {{ getRatingText(reviewForm.rating) }}
              </span>
            </div>
          </div>
          
          <div class="form-group">
            <label class="form-label">评价内容</label>
            <textarea 
              v-model="reviewForm.content"
              class="form-textarea"
              placeholder="分享一下你的使用体验吧..."
              rows="4"
              maxlength="500"
            ></textarea>
            <div class="char-count">{{ reviewForm.content?.length || 0 }}/500</div>
          </div>
          
          <div class="form-group">
            <label class="form-checkbox" @click="reviewForm.is_anonymous = !reviewForm.is_anonymous">
              <input 
                type="checkbox" 
                :checked="reviewForm.is_anonymous"
                @click.stop
              />
              <span>匿名评价</span>
            </label>
          </div>
        </div>
        
        <div class="modal-footer">
          <button class="btn-cancel" @click="closeReviewModal">取消</button>
          <button 
            class="btn-submit" 
            @click="submitReview"
            :disabled="submitting || reviewForm.rating === 0"
          >
            <span v-if="submitting">提交中...</span>
            <span v-else>提交评价</span>
          </button>
        </div>
      </div>
    </div>
    
    <div 
      v-if="showFollowModal" 
      class="modal-overlay"
      @click.self="closeFollowModal"
    >
      <div class="modal-content">
        <div class="modal-header">
          <h3 class="modal-title">发表追评</h3>
          <button class="modal-close" @click="closeFollowModal">×</button>
        </div>
        
        <div class="modal-body">
          <div class="product-preview">
            <img :src="currentOrder?.product_image" :alt="currentOrder?.product_name" class="preview-img" />
            <div class="preview-info">
              <h4 class="preview-name">{{ currentOrder?.product_name }}</h4>
            </div>
          </div>
          
          <div class="form-group">
            <label class="form-label">追评内容</label>
            <textarea 
              v-model="followForm.content"
              class="form-textarea"
              placeholder="分享一下你使用一段时间后的真实感受..."
              rows="4"
              maxlength="500"
            ></textarea>
            <div class="char-count">{{ followForm.content?.length || 0 }}/500</div>
          </div>
        </div>
        
        <div class="modal-footer">
          <button class="btn-cancel" @click="closeFollowModal">取消</button>
          <button 
            class="btn-submit" 
            @click="submitFollowReview"
            :disabled="submitting"
          >
            <span v-if="submitting">提交中...</span>
            <span v-else>提交追评</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getOrders, payOrder, cancelOrder, confirmOrder } from '@/api/order'
import { createReview, getOrderReview, checkCanFollowReview, createFollowReview } from '@/api/review'
import { getImageUrl, formatPrice, formatDate, getOrderStatusText } from '@/utils'
import type { ReviewCreateParams, FollowReviewCreateParams } from '@/types'

const router = useRouter()

const orders = ref<any[]>([])
const loading = ref(false)
const activeTab = ref('all')

const showReviewModal = ref(false)
const showFollowModal = ref(false)
const currentOrder = ref<any>(null)
const currentReviewId = ref<number>(0)
const submitting = ref(false)
const hoverStar = ref(0)

const reviewForm = reactive<ReviewCreateParams>({
  order_id: 0,
  rating: 0,
  content: '',
  is_anonymous: false
})

const followForm = reactive<FollowReviewCreateParams>({
  review_id: 0,
  content: ''
})

const filterTabs = [
  { value: 'all', label: '全部', status: undefined, is_reviewed: undefined },
  { value: 'pending', label: '待付款', status: 'pending', is_reviewed: undefined },
  { value: 'paid', label: '已付款', status: 'paid', is_reviewed: undefined },
  { value: 'shipped', label: '已发货', status: 'shipped', is_reviewed: undefined },
  { value: 'completed-pending', label: '待评价', status: 'completed', is_reviewed: false },
  { value: 'completed-reviewed', label: '已评价', status: 'completed', is_reviewed: true },
  { value: 'cancelled', label: '已取消', status: 'cancelled', is_reviewed: undefined }
]

const emptyHint = computed(() => {
  const tab = filterTabs.find(t => t.value === activeTab.value)
  if (!tab) return '暂无订单'
  switch (tab.value) {
    case 'pending': return '没有待付款的订单'
    case 'paid': return '没有已付款的订单'
    case 'shipped': return '没有已发货的订单'
    case 'completed-pending': return '没有待评价的订单'
    case 'completed-reviewed': return '没有已评价的订单'
    case 'cancelled': return '没有已取消的订单'
    default: return '快去选购商品吧！'
  }
})

const fetchOrders = async () => {
  loading.value = true
  const tab = filterTabs.find(t => t.value === activeTab.value)
  
  try {
    const params: any = {}
    if (tab && tab.status) {
      params.status = tab.status
    }
    if (tab && tab.is_reviewed !== undefined) {
      params.is_reviewed = tab.is_reviewed
    }
    
    const data = await getOrders(params)
    const orderList = (data || []).map(order => ({
      ...order,
      product_image: getImageUrl(order.product_image),
      has_follow: false
    }))
    
    for (const order of orderList) {
      if (order.is_reviewed && order.status === 'completed') {
        try {
          const review = await getOrderReview(order.id)
          if (review) {
            order.has_follow = review.has_follow || false
            order.review_id = review.id
          }
        } catch (e) {
          console.error('获取评价信息失败:', e)
        }
      }
    }
    
    orders.value = orderList
  } catch (error) {
    console.error('Failed to fetch orders:', error)
    orders.value = []
  } finally {
    loading.value = false
  }
}

const handleTabChange = (tab: any) => {
  activeTab.value = tab.value
  fetchOrders()
}

const goProducts = () => {
  router.push('/products')
}

const getStatusText = (status: string) => {
  return getOrderStatusText(status)
}

const getRatingText = (rating: number) => {
  const texts = ['', '非常差', '较差', '一般', '满意', '非常满意']
  return texts[rating] || ''
}

const handlePay = async (orderId: number) => {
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

const handleCancel = async (orderId: number) => {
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

const handleConfirm = async (orderId: number) => {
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

const openReviewModal = (order: any) => {
  currentOrder.value = order
  reviewForm.order_id = order.id
  reviewForm.rating = 0
  reviewForm.content = ''
  reviewForm.is_anonymous = false
  showReviewModal.value = true
}

const closeReviewModal = () => {
  showReviewModal.value = false
  currentOrder.value = null
}

const openFollowModal = async (order: any) => {
  if (!order.review_id) {
    try {
      const review = await getOrderReview(order.id)
      if (review) {
        order.review_id = review.id
        order.has_follow = review.has_follow || false
      } else {
        alert('未找到该订单的评价信息')
        return
      }
    } catch (e) {
      console.error('获取评价信息失败:', e)
      alert('获取评价信息失败')
      return
    }
  }
  
  if (order.has_follow) {
    alert('该评价已有追评')
    return
  }
  
  currentOrder.value = order
  currentReviewId.value = order.review_id
  followForm.review_id = order.review_id
  followForm.content = ''
  showFollowModal.value = true
}

const closeFollowModal = () => {
  showFollowModal.value = false
  currentOrder.value = null
  currentReviewId.value = 0
}

const submitReview = async () => {
  if (reviewForm.rating === 0) {
    alert('请选择评分')
    return
  }
  
  submitting.value = true
  try {
    await createReview({
      order_id: reviewForm.order_id,
      rating: reviewForm.rating,
      content: reviewForm.content,
      is_anonymous: reviewForm.is_anonymous
    })
    
    alert('评价成功！感谢您的反馈')
    closeReviewModal()
    fetchOrders()
  } catch (error: any) {
    console.error('Submit review failed:', error)
    alert(`评价失败: ${error.message || '请稍后重试'}`)
  } finally {
    submitting.value = false
  }
}

const submitFollowReview = async () => {
  submitting.value = true
  try {
    await createFollowReview({
      review_id: followForm.review_id,
      content: followForm.content
    })
    
    alert('追评成功！感谢您的反馈')
    closeFollowModal()
    fetchOrders()
  } catch (error: any) {
    console.error('Submit follow review failed:', error)
    alert(`追评失败: ${error.message || '请稍后重试'}`)
  } finally {
    submitting.value = false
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
  margin-bottom: 20px;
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

.filter-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 25px;
  padding-bottom: 15px;
  border-bottom: 1px solid #f5deb3;
}

.tab-btn {
  padding: 8px 20px;
  font-size: 0.95rem;
  color: #8b7355;
  background: #fffaf0;
  border: 1px solid #f5deb3;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.tab-btn:hover {
  background: #f5deb3;
  color: #5c3a21;
}

.tab-btn.active {
  background: linear-gradient(135deg, #87ceeb 0%, #4682b4 100%);
  color: white;
  border-color: #4682b4;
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

.header-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.status-badge {
  padding: 6px 15px;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
}

.review-badge {
  padding: 4px 12px;
  border-radius: 15px;
  font-size: 0.8rem;
  font-weight: 600;
  color: #fff;
  background: linear-gradient(135deg, #ff6b6b 0%, #ff8c00 100%);
  animation: pulse 1.5s infinite;
}

.follow-badge {
  padding: 4px 12px;
  border-radius: 15px;
  font-size: 0.8rem;
  font-weight: 600;
  color: #fff;
  background: linear-gradient(135deg, #6b9bff 0%, #6b6bff 100%);
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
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
  margin: 0 0 8px 0;
}

.review-status {
  display: flex;
  gap: 8px;
}

.reviewed-tag {
  padding: 2px 8px;
  font-size: 0.8rem;
  background: #e8f5e9;
  color: #43a047;
  border-radius: 4px;
}

.followed-tag {
  padding: 2px 8px;
  font-size: 0.8rem;
  background: #e3f2fd;
  color: #1976d2;
  border-radius: 4px;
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

.btn-review {
  background: linear-gradient(135deg, #ff8c00 0%, #ff6b35 100%);
  color: white;
}

.btn-review:hover {
  transform: translateY(-1px);
  box-shadow: 0 3px 10px rgba(255, 140, 0, 0.4);
}

.btn-follow {
  background: linear-gradient(135deg, #6b9bff 0%, #6b6bff 100%);
  color: white;
}

.btn-follow:hover {
  transform: translateY(-1px);
  box-shadow: 0 3px 10px rgba(107, 155, 255, 0.4);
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
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.product-preview {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: #fffaf0;
  border-radius: 12px;
}

.preview-img {
  width: 60px;
  height: 60px;
  object-fit: cover;
  border-radius: 10px;
}

.preview-info {
  flex: 1;
}

.preview-name {
  font-size: 1rem;
  font-weight: 600;
  color: #5c3a21;
  margin: 0;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.form-label {
  font-size: 0.95rem;
  font-weight: 600;
  color: #5c3a21;
}

.required {
  color: #ff6b6b;
}

.rating-stars {
  display: flex;
  align-items: center;
  gap: 5px;
}

.star {
  font-size: 2rem;
  color: #ddd;
  cursor: pointer;
  transition: all 0.2s ease;
}

.star:hover {
  transform: scale(1.1);
}

.star.active,
.star.hover {
  color: #ffd700;
}

.rating-text {
  margin-left: 10px;
  font-size: 0.95rem;
  color: #ff8c00;
  font-weight: 600;
}

.form-textarea {
  padding: 12px 16px;
  font-size: 1rem;
  border: 2px solid #f5deb3;
  border-radius: 12px;
  outline: none;
  transition: all 0.3s ease;
  font-family: inherit;
  resize: none;
}

.form-textarea:focus {
  border-color: #87ceeb;
}

.char-count {
  align-self: flex-end;
  font-size: 0.85rem;
  color: #8b7355;
}

.form-checkbox {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 0.95rem;
  color: #5c3a21;
}

.form-checkbox input {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.modal-footer {
  display: flex;
  gap: 15px;
  padding: 20px 25px;
  border-top: 2px solid #f5deb3;
}

.btn-cancel,
.btn-submit {
  flex: 1;
  padding: 12px;
  font-size: 1rem;
  font-weight: bold;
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
  background: #e6d5b8;
}

.btn-submit {
  color: white;
  background: linear-gradient(135deg, #ff8c00 0%, #ff6b35 100%);
}

.btn-submit:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 3px 10px rgba(255, 140, 0, 0.4);
}

.btn-submit:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 600px) {
  .filter-tabs {
    gap: 8px;
  }
  
  .tab-btn {
    padding: 6px 16px;
    font-size: 0.85rem;
  }
  
  .order-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .header-right {
    width: 100%;
    justify-content: space-between;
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
