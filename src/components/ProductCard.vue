<template>
  <div class="product-card">
    <div class="product-image">
      <img :src="product.image" :alt="product.name" class="product-img" />
    </div>
    <div class="product-info">
      <h3 class="product-name">{{ product.name }}</h3>
      <div class="product-row">
        <span class="product-price">${{ product.price.toFixed(2) }}</span>
        <div class="product-actions">
          <button class="buy-btn" @click.stop="handleBuy">购买</button>
          <button class="cart-btn" @click.stop="handleAddToCart">🛒</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useCart } from '../composables/useCart.js'

const props = defineProps({
  product: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['buy', 'add-to-cart'])

const { addToCart } = useCart()

const handleAddToCart = () => {
  addToCart(props.product, 1)
  emit('add-to-cart', props.product)
}

const handleBuy = () => {
  emit('buy', props.product)
}
</script>

<style scoped>
.product-card {
  background-color: white;
  border-radius: 25px;
  overflow: hidden;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  cursor: pointer;
  border: 3px solid #f5deb3;
  display: flex;
  flex-direction: column;
}

.product-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.product-image {
  width: 100%;
  aspect-ratio: 1/1;
  overflow: hidden;
  background-color: #f9f5f0;
  flex-shrink: 0;
}

.product-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-info {
  padding: 15px;
  flex-shrink: 0;
}

.product-name {
  font-size: 1.1rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 10px 0;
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
  font-size: 1.3rem;
  font-weight: bold;
  color: #5c3a21;
}

.product-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

.buy-btn {
  padding: 8px 16px;
  font-size: 0.9rem;
  font-weight: bold;
  color: white;
  background-color: #ff6b6b;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.buy-btn:hover {
  background-color: #e55555;
  transform: scale(1.05);
}

.cart-btn {
  width: 35px;
  height: 35px;
  border-radius: 50%;
  border: none;
  background-color: #add8e6;
  font-size: 1.2rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  flex-shrink: 0;
}

.cart-btn:hover {
  background-color: #87ceeb;
  transform: scale(1.1);
}
</style>
