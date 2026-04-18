<template>
  <div class="app">
    <NavBar 
      :isLoggedIn="isLoggedIn" 
      :username="username"
      @openLogin="showLogin = true"
      @logout="handleLogout"
      @openCart="handleOpenCart"
      @openOrders="handleOpenOrders"
    />
    
    <main v-if="!showLogin && !showRegister && !showCart && !showOrderConfirm && !showOrders" class="main-content">
      <div class="grid-layout">
        <section class="hero-panel">
          <div class="hero-bg">
            <img 
              src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=happy%20golden%20retriever%20dog%20and%20cute%20tabby%20cat%20sitting%20together%20in%20cozy%20living%20room%20with%20sunlight%20warm%20atmosphere&image_size=landscape_16_9" 
              alt="背景" 
              class="hero-bg-img" 
            />
          </div>
          <div class="hero-content">
            <h2 class="hero-title">
              分享快乐瞬间，<br />
              宠爱你的毛孩子！
            </h2>
            <p class="hero-subtitle">
              欢迎来到"毛茸茸的家"——你的宠物社交与购物乐园。
            </p>
            <div class="hero-buttons">
              <button class="btn btn-primary" @click="showLogin = true">开始分享</button>
              <button class="btn btn-secondary">探索商城</button>
            </div>
          </div>
        </section>
        
        <section class="pets-section top-right">
          <div class="section-header">
            <h2 class="section-title">本周精选宠物瞬间</h2>
            <div class="decoration">
              <span class="arrow">↶</span>
              <span class="heart">❤️</span>
            </div>
          </div>
          <div class="pet-cards horizontal">
            <PetCard v-for="pet in topRightPets" :key="pet.id" :pet="pet" />
          </div>
        </section>
        
        <section class="pets-section bottom-left">
          <div class="section-header">
            <h2 class="section-title">本周精选宠物瞬间</h2>
            <div class="decoration">
              <span class="heart">❤️</span>
              <span class="heart">❤️</span>
            </div>
          </div>
          <div class="pet-cards horizontal">
            <PetCard v-for="pet in bottomLeftPets" :key="pet.id" :pet="pet" />
          </div>
        </section>
        
        <section class="products-section">
          <div class="section-header">
            <h2 class="section-title">毛孩子精品推荐</h2>
            <div class="decoration">
              <span class="heart">❤️</span>
            </div>
          </div>
          <div class="product-cards">
            <ProductCard 
              v-for="product in products" 
              :key="product.id" 
              :product="product"
              @buy="handleBuyProduct"
              @add-to-cart="handleAddToCart"
            />
          </div>
        </section>
      </div>
    </main>
    
    <div v-if="showLogin" class="auth-modal">
      <Login 
        @switchToRegister="switchToRegister" 
        @loginSuccess="handleLoginSuccess"
        @close="showLogin = false"
      />
    </div>
    
    <div v-if="showRegister" class="auth-modal">
      <Register 
        @switchToLogin="switchToLogin" 
        @registerSuccess="handleRegisterSuccess"
        @close="showRegister = false"
      />
    </div>
    
    <div v-if="showCart" class="auth-modal">
      <CartModal 
        @close="showCart = false"
        @checkout="handleCheckoutCart"
      />
    </div>
    
    <div v-if="showOrderConfirm" class="auth-modal">
      <OrderConfirm 
        :isLoggedIn="isLoggedIn"
        :orderItems="currentOrderItems"
        @close="showOrderConfirm = false"
        @goLogin="showLogin = true; showOrderConfirm = false"
        @success="handleOrderSuccess"
      />
    </div>
    
    <div v-if="showOrders" class="auth-modal">
      <MyOrders 
        :isLoggedIn="isLoggedIn"
        @close="showOrders = false"
        @goLogin="showLogin = true; showOrders = false"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import NavBar from './components/NavBar.vue'
import PetCard from './components/PetCard.vue'
import ProductCard from './components/ProductCard.vue'
import Login from './views/Login.vue'
import Register from './views/Register.vue'
import CartModal from './components/CartModal.vue'
import OrderConfirm from './components/OrderConfirm.vue'
import MyOrders from './components/MyOrders.vue'
import { useCart } from './composables/useCart.js'

const { cartItems, addToCart, loadCart } = useCart()

const isLoggedIn = ref(false)
const username = ref('')
const showLogin = ref(false)
const showRegister = ref(false)
const showCart = ref(false)
const showOrderConfirm = ref(false)
const showOrders = ref(false)

const currentOrderItems = ref([])
const products = ref([])
const loadingProducts = ref(false)

const topRightPets = [
  {
    id: 1,
    name: 'Buddy',
    username: 'username',
    likes: 120,
    comments: 35,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20sleeping%20cat%20close%20up%20photo&image_size=square'
  },
  {
    id: 2,
    name: 'Lily',
    username: 'Lily',
    likes: 120,
    comments: 35,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20happy%20golden%20retriever%20dog%20running%20in%20grass&image_size=square'
  },
  {
    id: 3,
    name: 'Hamster',
    username: 'hamster',
    likes: 120,
    comments: 35,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20hamster%20holding%20food%20close%20up&image_size=square'
  },
  {
    id: 4,
    name: 'Rabbit',
    username: 'rubbnma',
    likes: 120,
    comments: 35,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20rabbit%20sitting%20in%20grass&image_size=square'
  }
]

const bottomLeftPets = [
  {
    id: 5,
    name: 'Buddy',
    username: 'username',
    likes: 120,
    comments: 1,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20sleeping%20cat%20close%20up%20photo&image_size=square'
  },
  {
    id: 6,
    name: 'Lily',
    username: 'Lily',
    likes: 35,
    comments: 10,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20happy%20golden%20retriever%20dog%20running%20in%20grass&image_size=square'
  },
  {
    id: 7,
    name: 'Hamster',
    username: 'hamster',
    likes: 25,
    comments: 1,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20hamster%20holding%20food%20close%20up&image_size=square'
  },
  {
    id: 8,
    name: 'Rabbit',
    username: 'rubbnma',
    likes: 35,
    comments: 1,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20rabbit%20sitting%20in%20grass&image_size=square'
  }
]

const getDefaultProducts = () => [
  {
    id: 1,
    name: '舒适猫窝',
    price: 45.00,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cozy%20soft%20cat%20bed%20round%20shape&image_size=square'
  },
  {
    id: 2,
    name: '营养狗粮',
    price: 29.99,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=premium%20dog%20food%20bag%20with%20dog%20image&image_size=square'
  },
  {
    id: 3,
    name: '互动玩具',
    price: 18.50,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20toys%20balls%20and%20chew%20toys&image_size=square'
  }
]

const fetchProducts = async () => {
  loadingProducts.value = true
  try {
    const response = await fetch('/api/products/featured?limit=3')
    if (response.ok) {
      const data = await response.json()
      if (data && data.length > 0) {
        products.value = data.map(p => ({
          id: p.id,
          name: p.name,
          price: parseFloat(p.price),
          image: p.image_url
        }))
      } else {
        products.value = getDefaultProducts()
      }
    } else {
      products.value = getDefaultProducts()
    }
  } catch (error) {
    console.error('Failed to fetch products:', error)
    products.value = getDefaultProducts()
  } finally {
    loadingProducts.value = false
  }
}

const checkLoginStatus = () => {
  const token = localStorage.getItem('token')
  const storedUsername = localStorage.getItem('username')
  if (token && storedUsername) {
    isLoggedIn.value = true
    username.value = storedUsername
  } else {
    isLoggedIn.value = false
    username.value = ''
  }
}

const handleLoginSuccess = (data) => {
  isLoggedIn.value = true
  username.value = data.username
  showLogin.value = false
}

const handleRegisterSuccess = (data) => {
  showRegister.value = false
  showLogin.value = true
}

const handleLogout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('username')
  isLoggedIn.value = false
  username.value = ''
}

const switchToRegister = () => {
  showLogin.value = false
  showRegister.value = true
}

const switchToLogin = () => {
  showRegister.value = false
  showLogin.value = true
}

const handleOpenCart = () => {
  showCart.value = true
}

const handleOpenOrders = () => {
  showOrders.value = true
}

const handleBuyProduct = (product) => {
  currentOrderItems.value = [{
    id: product.id,
    name: product.name,
    price: product.price,
    image: product.image,
    quantity: 1
  }]
  showOrderConfirm.value = true
}

const handleAddToCart = (product) => {
  addToCart(product, 1)
}

const handleCheckoutCart = () => {
  currentOrderItems.value = [...cartItems.value]
  showOrderConfirm.value = true
}

const handleOrderSuccess = () => {
  showOrderConfirm.value = false
  showOrders.value = true
}

onMounted(() => {
  checkLoginStatus()
  loadCart()
  fetchProducts()
})
</script>

<style scoped>
.app {
  min-height: 100vh;
  background-color: #fff8e6;
  background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><text x="10" y="40" font-size="30" opacity="0.05">🐾</text><text x="60" y="80" font-size="20" opacity="0.05">🐾</text></svg>');
}

.main-content {
  padding: 20px;
  max-width: 1600px;
  margin: 0 auto;
}

.grid-layout {
  display: grid;
  grid-template-columns: 1.2fr 0.8fr;
  grid-template-rows: auto auto;
  gap: 40px;
}

.grid-layout > * {
  align-self: stretch;
}

.hero-panel {
  grid-column: 1;
  grid-row: 1;
  position: relative;
  border-radius: 30px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  min-height: 400px;
}

.hero-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
}

.hero-bg-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.hero-content {
  position: relative;
  z-index: 2;
  padding: 60px 50px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 25px;
  width: 50%;
  height: 100%;
  background: linear-gradient(to right, rgba(255, 250, 240, 0.95), rgba(255, 250, 240, 0.7), transparent);
}

.hero-title {
  font-size: 2.8rem;
  font-weight: bold;
  color: #5c3a21;
  line-height: 1.3;
  margin: 0;
}

.hero-subtitle {
  font-size: 1.2rem;
  color: #8b7355;
  line-height: 1.6;
  margin: 0;
}

.hero-buttons {
  display: flex;
  gap: 20px;
  margin-top: 15px;
}

.btn {
  padding: 15px 40px;
  font-size: 1.3rem;
  font-weight: bold;
  border: none;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary {
  background-color: #add8e6;
  color: #5c3a21;
}

.btn-primary:hover {
  background-color: #87ceeb;
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(173, 216, 230, 0.4);
}

.btn-secondary {
  background-color: #ffdab9;
  color: #5c3a21;
}

.btn-secondary:hover {
  background-color: #ffcba4;
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(255, 218, 185, 0.4);
}

.pets-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.top-right {
  grid-column: 2;
  grid-row: 1;
}

.bottom-left {
  grid-column: 1;
  grid-row: 2;
}

.products-section {
  grid-column: 2;
  grid-row: 2;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
}

.section-title {
  font-size: 1.8rem;
  color: #5c3a21;
  margin: 0;
  font-weight: bold;
}

.decoration {
  display: flex;
  align-items: center;
  gap: 5px;
}

.arrow {
  font-size: 2rem;
  color: #8b7355;
}

.heart {
  font-size: 1.5rem;
  color: #ff6b6b;
}

.pet-cards {
  display: grid;
  gap: 20px;
  align-items: start;
}

.pet-cards.horizontal {
  grid-template-columns: repeat(4, 1fr);
}

.product-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  align-items: start;
}

.auth-modal {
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
  overflow-y: auto;
  backdrop-filter: blur(4px);
}

.auth-modal > * {
  position: relative;
  z-index: 1;
}

@media (max-width: 1400px) {
  .grid-layout {
    grid-template-columns: 1fr;
  }
  
  .hero-panel {
    grid-column: 1;
    grid-row: 1;
  }
  
  .top-right {
    grid-column: 1;
    grid-row: 2;
  }
  
  .bottom-left {
    grid-column: 1;
    grid-row: 3;
  }
  
  .products-section {
    grid-column: 1;
    grid-row: 4;
  }
  
  .pet-cards.horizontal {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .product-cards {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .hero-content {
    width: 100%;
    background: rgba(255, 250, 240, 0.85);
  }
}

@media (max-width: 768px) {
  .main-content {
    padding: 10px;
  }
  
  .hero-panel {
    min-height: 300px;
  }
  
  .hero-content {
    padding: 30px 20px;
    width: 100%;
    background: rgba(255, 250, 240, 0.9);
  }
  
  .hero-title {
    font-size: 1.8rem;
  }
  
  .hero-buttons {
    flex-direction: column;
  }
  
  .btn {
    width: 100%;
    text-align: center;
  }
  
  .pet-cards.horizontal {
    grid-template-columns: 1fr;
  }
  
  .product-cards {
    grid-template-columns: 1fr;
  }
}
</style>
