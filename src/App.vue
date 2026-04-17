<template>
  <div class="app">
    <NavBar />
    <main class="main-content">
      <HeroSection />
      <section class="featured-section">
        <div class="pets-section">
          <h2 class="section-title">本周精选宠物瞬间</h2>
          <div class="pet-cards">
            <PetCard v-for="pet in pets" :key="pet.id" :pet="pet" />
          </div>
        </div>
        <div class="products-section">
          <h2 class="section-title">毛孩子精品推荐</h2>
          <div class="product-cards">
            <ProductCard v-for="product in products" :key="product.id" :product="product" />
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import NavBar from './components/NavBar.vue'
import HeroSection from './components/HeroSection.vue'
import PetCard from './components/PetCard.vue'
import ProductCard from './components/ProductCard.vue'

const pets = [
  {
    id: 1,
    name: 'Buddy',
    username: 'username',
    likes: 120,
    comments: 1,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20sleeping%20cat%20close%20up%20photo&image_size=square'
  },
  {
    id: 2,
    name: 'Lily',
    username: 'Lily',
    likes: 35,
    comments: 10,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20happy%20golden%20retriever%20dog%20running%20in%20grass&image_size=square'
  },
  {
    id: 3,
    name: 'Hamster',
    username: 'hamster',
    likes: 25,
    comments: 1,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20hamster%20holding%20food%20close%20up&image_size=square'
  },
  {
    id: 4,
    name: 'Rabbit',
    username: 'rubbnma',
    likes: 35,
    comments: 1,
    image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cute%20rabbit%20sitting%20in%20grass&image_size=square'
  }
]

const products = [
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
</script>

<style scoped>
.app {
  min-height: 100vh;
  background-color: #fff8e6;
  background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><text x="10" y="40" font-size="30" opacity="0.05">🐾</text><text x="60" y="80" font-size="20" opacity="0.05">🐾</text></svg>');
}

.main-content {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.featured-section {
  display: grid;
  grid-template-columns: 1.2fr 0.8fr;
  gap: 40px;
  margin-top: 40px;
}

.section-title {
  font-size: 2rem;
  color: #5c3a21;
  margin-bottom: 30px;
  position: relative;
  padding-left: 10px;
}

.pet-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.product-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

@media (max-width: 1200px) {
  .featured-section {
    grid-template-columns: 1fr;
  }
  
  .pet-cards {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .product-cards {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .main-content {
    padding: 10px;
  }
  
  .pet-cards {
    grid-template-columns: 1fr;
  }
  
  .product-cards {
    grid-template-columns: 1fr;
  }
}
</style>
