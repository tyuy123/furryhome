import { defineStore } from 'pinia'
import { ref, computed, watch } from 'vue'
import type { CartItem } from '@/types'

const CART_KEY = 'furryhome_cart'

export const useCartStore = defineStore('cart', () => {
  const cartItems = ref<CartItem[]>([])

  const loadCart = () => {
    const saved = localStorage.getItem(CART_KEY)
    if (saved) {
      try {
        cartItems.value = JSON.parse(saved) as CartItem[]
      } catch {
        cartItems.value = []
      }
    }
  }

  const saveCart = () => {
    localStorage.setItem(CART_KEY, JSON.stringify(cartItems.value))
  }

  const cartCount = computed(() => {
    return cartItems.value.reduce((sum: number, item) => sum + item.quantity, 0)
  })

  const cartTotal = computed(() => {
    return cartItems.value.reduce((sum: number, item) => sum + item.price * item.quantity, 0)
  })

  const addToCart = (product: { id: number; name: string; price: number; image: string }, quantity = 1) => {
    const existing = cartItems.value.find(item => item.id === product.id)
    if (existing) {
      existing.quantity += quantity
    } else {
      cartItems.value.push({
        id: product.id,
        name: product.name,
        price: product.price,
        image: product.image,
        quantity: quantity
      })
    }
  }

  const removeFromCart = (productId: number) => {
    const index = cartItems.value.findIndex(item => item.id === productId)
    if (index > -1) {
      cartItems.value.splice(index, 1)
    }
  }

  const updateQuantity = (productId: number, quantity: number) => {
    const item = cartItems.value.find(item => item.id === productId)
    if (item) {
      if (quantity <= 0) {
        removeFromCart(productId)
      } else {
        item.quantity = quantity
      }
    }
  }

  const clearCart = () => {
    cartItems.value = []
  }

  watch(cartItems, saveCart, { deep: true })

  loadCart()

  return {
    cartItems,
    cartCount,
    cartTotal,
    addToCart,
    removeFromCart,
    updateQuantity,
    clearCart,
    loadCart
  }
})
