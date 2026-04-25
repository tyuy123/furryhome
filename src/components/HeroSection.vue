<template>
  <section class="hero-section">
    <div class="hero-container">
      <div class="hero-content">
        <h2 class="hero-title">
          分享快乐瞬间，<br />
          宠爱你的毛孩子！
        </h2>
        <p class="hero-subtitle">
          欢迎来到"毛茸茸的家"——你的宠物社交与购物乐园。
        </p>
        <div class="hero-buttons">
          <button class="btn btn-primary">开始分享</button>
          <button class="btn btn-secondary">探索商城</button>
        </div>
      </div>
      <div class="hero-image">
        <img 
          src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=happy%20golden%20retriever%20dog%20and%20cute%20tabby%20cat%20sitting%20together%20in%20cozy%20living%20room%20with%20sunlight%20warm%20atmosphere&image_size=landscape_16_9" 
          alt="宠物" 
          class="hero-img" 
        />
      </div>
    </div>
  </section>
</template>

<script setup>
</script>

<style scoped>
.hero-section {
  background-color: var(--bg-secondary);
  border-radius: 30px;
  overflow: hidden;
  margin: 20px 0;
  box-shadow: 0 4px 20px var(--shadow-color);
  transition: background-color 0.3s ease;
}

.hero-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  align-items: center;
  min-height: 500px;
}

.hero-content {
  padding: 60px;
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.hero-title {
  font-size: 3rem;
  font-weight: bold;
  color: var(--text-primary);
  line-height: 1.3;
  margin: 0;
  transition: color 0.3s ease;
}

.hero-subtitle {
  font-size: 1.3rem;
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
  transition: color 0.3s ease;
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
  background-color: var(--accent-light-blue);
  color: var(--text-primary);
}

.btn-primary:hover {
  background-color: var(--accent-blue);
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(96, 165, 250, 0.4);
}

.btn-secondary {
  background-color: var(--accent-peach);
  color: var(--text-primary);
}

.btn-secondary:hover {
  background-color: var(--accent-orange);
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(251, 146, 60, 0.4);
}

.hero-image {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.hero-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

@media (max-width: 1024px) {
  .hero-container {
    grid-template-columns: 1fr;
    min-height: auto;
  }
  
  .hero-content {
    padding: 40px;
    order: 1;
  }
  
  .hero-image {
    order: 2;
    height: 300px;
  }
  
  .hero-title {
    font-size: 2.2rem;
  }
}

@media (max-width: 768px) {
  .hero-content {
    padding: 30px 20px;
  }
  
  .hero-title {
    font-size: 1.8rem;
  }
  
  .hero-subtitle {
    font-size: 1.1rem;
  }
  
  .hero-buttons {
    flex-direction: column;
  }
  
  .btn {
    width: 100%;
    text-align: center;
  }
}
</style>
