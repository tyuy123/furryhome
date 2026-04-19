<template>
  <div class="cart-modal">
    <div class="cart-content">
      <div class="cart-header">
        <h2 class="cart-title">🛒 购物车</h2>
        <button class="close-btn" @click="$emit('close')">✕</button>
      </div>
      
      <div v-if="cartCount === 0" class="cart-empty">
        <div class="empty-icon">🐾</div>
        <p class="empty-text">购物车是空的</p>
        <p class="empty-hint">快去选购商品吧！</p>
        <button class="btn-go-shop" @click="$emit('close')">去逛逛</button>
      </div>
      
      <div v-else class="cart-body">
        <div class="cart-items">
          <div v-for="item in cartItems" :key="item.id" class="cart-item">
            <div class="item-image">
              <img :src="item.image" :alt="item.name" class="item-img" />
            </div>
            <div class="item-info">
              <h3 class="item-name">{{ item.name }}</h3>
              <p class="item-price">${{ item.price.toFixed(2) }}</p>
              <div class="item-quantity">
                <button class="qty-btn" @click="updateQuantity(item.id, item.quantity - 1)">−</button>
                <span class="qty-value">{{ item.quantity }}</span>
                <button class="qty-btn" @click="updateQuantity(item.id, item.quantity + 1)">+</button>
              </div>
            </div>
            <button class="remove-btn" @click="removeFromCart(item.id)">🗑️</button>
          </div>
        </div>
        
        <div class="cart-footer">
          <div class="cart-summary">
            <span class="summary-label">合计：</span>
            <span class="summary-price">${{ cartTotal.toFixed(2) }}</span>
          </div>
          <div class="cart-buttons">
            <button class="btn-clear" @click="handleClearCart">清空购物车</button>
            <button class="btn-checkout" @click="handleCheckout">去结算</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useCart } from '../composables/useCart.js'

const emit = defineEmits(['close', 'checkout'])

const { cartItems, cartCount, cartTotal, removeFromCart, updateQuantity, clearCart } = useCart()

const handleClearCart = () => {
  if (confirm('确定要清空购物车吗？')) {
    clearCart()
  }
}

const handleCheckout = () => {
  emit('checkout')
  emit('close')
}
</script>

<style scoped>
.cart-modal {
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

.cart-content {
  position: relative;
  background: #fffaf0;
  border-radius: 25px;
  width: 100%;
  max-width: 500px;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.2);
  border: 3px solid #f5deb3;
}

.cart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 25px;
  border-bottom: 2px solid #f5deb3;
  flex-shrink: 0;
}

.cart-title {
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

.cart-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 50px 20px;
  gap: 15px;
}

.empty-icon {
  font-size: 4rem;
  animation: bounce 2s infinite;
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.empty-text {
  font-size: 1.3rem;
  color: #5c3a21;
  font-weight: bold;
  margin: 0;
}

.empty-hint {
  font-size: 1rem;
  color: #8b7355;
  margin: 0;
}

.btn-go-shop {
  padding: 12px 30px;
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

.btn-go-shop:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(173, 216, 230, 0.4);
}

.cart-body {
  display: flex;
  flex-direction: column;
  max-height: calc(80vh - 120px);
}

.cart-items {
  flex: 1;
  overflow-y: auto;
  padding: 15px 20px;
}

.cart-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: white;
  border-radius: 15px;
  margin-bottom: 12px;
  border: 2px solid #f5deb3;
}

.item-image {
  width: 70px;
  height: 70px;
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
  font-size: 1rem;
  color: #5c3a21;
  margin: 0 0 5px 0;
  font-weight: bold;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.item-price {
  font-size: 1.1rem;
  color: #ff6b6b;
  font-weight: bold;
  margin: 0 0 8px 0;
}

.item-quantity {
  display: flex;
  align-items: center;
  gap: 10px;
}

.qty-btn {
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 50%;
  background-color: #add8e6;
  color: #5c3a21;
  font-size: 1.2rem;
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
  font-size: 1rem;
  font-weight: bold;
  color: #5c3a21;
  min-width: 25px;
  text-align: center;
}

.remove-btn {
  background: none;
  border: none;
  font-size: 1.3rem;
  cursor: pointer;
  padding: 5px;
  opacity: 0.6;
  transition: all 0.3s ease;
}

.remove-btn:hover {
  opacity: 1;
  transform: scale(1.1);
}

.cart-footer {
  padding: 20px 25px;
  border-top: 2px solid #f5deb3;
  flex-shrink: 0;
}

.cart-summary {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  margin-bottom: 15px;
}

.summary-label {
  font-size: 1rem;
  color: #8b7355;
  margin-right: 10px;
}

.summary-price {
  font-size: 1.5rem;
  color: #ff6b6b;
  font-weight: bold;
}

.cart-buttons {
  display: flex;
  gap: 12px;
}

.btn-clear {
  flex: 1;
  padding: 12px;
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
  padding: 12px;
  font-size: 1rem;
  font-weight: bold;
  color: white;
  background: linear-gradient(135deg, #ff6b6b 0%, #e55555 100%);
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-checkout:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(255, 107, 107, 0.4);
}

@media (max-width: 480px) {
  .cart-modal {
    padding: 10px;
  }
  
  .cart-content {
    max-height: 90vh;
    border-radius: 20px;
  }
  
  .cart-header {
    padding: 15px 20px;
  }
  
  .cart-title {
    font-size: 1.3rem;
  }
  
  .cart-buttons {
    flex-direction: column;
  }
}
</style>
