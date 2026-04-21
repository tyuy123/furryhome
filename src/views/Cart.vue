<template>
  <div class="cart-page">
    <div class="page-header">
      <h1 class="page-title">🛒 购物车</h1>
      <p class="page-subtitle">共 {{ cartStore.cartCount }} 件商品</p>
    </div>
    
    <div v-if="cartStore.cartCount === 0" class="cart-empty">
      <div class="empty-icon">🐾</div>
      <p class="empty-text">购物车是空的</p>
      <p class="empty-hint">快去选购商品吧！</p>
      <button class="btn-go-shop" @click="goProducts">去逛逛</button>
    </div>
    
    <div v-else class="cart-content">
      <div class="cart-items">
        <div v-for="item in cartStore.cartItems" :key="item.id" class="cart-item">
          <div class="item-image">
            <img :src="item.image" :alt="item.name" class="item-img" />
          </div>
          <div class="item-info">
            <h3 class="item-name">{{ item.name }}</h3>
            <p class="item-price">¥{{ formatPrice(item.price) }}</p>
            <div class="item-quantity">
              <button class="qty-btn" @click="updateQuantity(item.id, item.quantity - 1)">−</button>
              <span class="qty-value">{{ item.quantity }}</span>
              <button class="qty-btn" @click="updateQuantity(item.id, item.quantity + 1)">+</button>
            </div>
          </div>
          <div class="item-actions">
            <button class="remove-btn" @click="removeItem(item.id)">🗑️</button>
          </div>
        </div>
      </div>
      
      <div class="cart-summary">
        <div class="summary-row">
          <span class="summary-label">商品数量：</span>
          <span class="summary-value">{{ cartStore.cartCount }} 件</span>
        </div>
        <div class="summary-row">
          <span class="summary-label">商品金额：</span>
          <span class="summary-value">¥{{ formatPrice(cartStore.cartTotal) }}</span>
        </div>
        <div class="summary-row total">
          <span class="summary-label">合计：</span>
          <span class="summary-value price">¥{{ formatPrice(cartStore.cartTotal) }}</span>
        </div>
        <div class="summary-actions">
          <button class="btn-clear" @click="handleClearCart">清空购物车</button>
          <button class="btn-checkout" @click="handleCheckout">去结算</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useCartStore } from '@/stores/cart'
import { formatPrice } from '@/utils'

const router = useRouter()
const cartStore = useCartStore()

const goProducts = () => {
  router.push('/products')
}

const updateQuantity = (productId, quantity) => {
  cartStore.updateQuantity(productId, quantity)
}

const removeItem = (productId) => {
  if (confirm('确定要删除这件商品吗？')) {
    cartStore.removeFromCart(productId)
  }
}

const handleClearCart = () => {
  if (confirm('确定要清空购物车吗？')) {
    cartStore.clearCart()
  }
}

const handleCheckout = () => {
  if (!cartStore.cartCount) {
    alert('购物车是空的')
    return
  }
  router.push('/order-confirm')
}
</script>

<style scoped>
.cart-page {
  max-width: 1200px;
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

.cart-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  gap: 20px;
}

.empty-icon {
  font-size: 5rem;
  animation: bounce 2s infinite;
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-15px); }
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

.cart-content {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 30px;
}

.cart-items {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.cart-item {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 20px;
  background: #fffaf0;
  border-radius: 20px;
  border: 2px solid #f5deb3;
}

.item-image {
  width: 100px;
  height: 100px;
  border-radius: 15px;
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
  font-size: 1.2rem;
  color: #5c3a21;
  margin: 0 0 8px 0;
  font-weight: bold;
}

.item-price {
  font-size: 1.3rem;
  color: #ff6b6b;
  font-weight: bold;
  margin: 0 0 12px 0;
}

.item-quantity {
  display: flex;
  align-items: center;
  gap: 15px;
}

.qty-btn {
  width: 32px;
  height: 32px;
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

.item-actions {
  flex-shrink: 0;
}

.remove-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 10px;
  opacity: 0.6;
  transition: all 0.3s ease;
}

.remove-btn:hover {
  opacity: 1;
  transform: scale(1.1);
}

.cart-summary {
  background: #fffaf0;
  border-radius: 20px;
  padding: 25px;
  border: 2px solid #ffe4b5;
  height: fit-content;
  position: sticky;
  top: 20px;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px dashed #f5deb3;
}

.summary-row:last-of-type {
  border-bottom: none;
}

.summary-row.total {
  padding: 20px 0;
  margin-top: 10px;
  border-top: 2px solid #ffe4b5;
}

.summary-label {
  font-size: 1rem;
  color: #8b7355;
}

.summary-value {
  font-size: 1.1rem;
  font-weight: bold;
  color: #5c3a21;
}

.summary-value.price {
  font-size: 1.5rem;
  color: #ff6b6b;
}

.summary-actions {
  display: flex;
  gap: 15px;
  margin-top: 25px;
}

.btn-clear {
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

.btn-clear:hover {
  background-color: #e6d5b8;
}

.btn-checkout {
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
}

.btn-checkout:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(255, 107, 107, 0.4);
}

@media (max-width: 900px) {
  .cart-content {
    grid-template-columns: 1fr;
  }
  
  .cart-summary {
    order: -1;
    position: static;
  }
}

@media (max-width: 600px) {
  .cart-item {
    flex-wrap: wrap;
    gap: 15px;
  }
  
  .item-image {
    width: 80px;
    height: 80px;
  }
  
  .item-info {
    flex: 1;
    min-width: 0;
  }
  
  .summary-actions {
    flex-direction: column;
  }
}
</style>
