<template>
  <nav class="navbar">
    <div class="nav-container">
      <div class="logo-section">
        <div class="logo-icon">
          <img src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20cartoon%20icon%20circle%20logo&image_size=square" alt="Logo" class="logo-img" />
        </div>
        <h1 class="logo-text">毛茸茸的家</h1>
      </div>
      
      <div class="nav-menu">
        <div class="nav-item active">
          <div class="nav-icon home-icon">🏠</div>
          <span class="nav-text">首页</span>
        </div>
        <div class="nav-item">
          <div class="nav-icon paws-icon">🐾</div>
          <span class="nav-text">社区分享</span>
        </div>
        <div class="nav-item">
          <div class="nav-icon shop-icon">🛍️</div>
          <span class="nav-text">宠物店铺</span>
        </div>
        <div class="nav-item">
          <div class="nav-icon user-icon">👤</div>
          <span class="nav-text">登录/登册</span>
        </div>
      </div>
      
      <div class="search-section">
        <div class="search-box">
          <span class="search-icon">🔍</span>
          <input type="text" placeholder="Search for friends or supplies" class="search-input" />
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
</script>

<style scoped>
.navbar {
  background-color: #fff8e6;
  padding: 20px 40px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.nav-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1400px;
  margin: 0 auto;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 15px;
}

.logo-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background-color: #ffe4b5;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border: 3px solid #d2691e;
}

.logo-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.logo-text {
  font-size: 2.5rem;
  color: #5c3a21;
  font-weight: bold;
}

.nav-menu {
  display: flex;
  gap: 20px;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 10px 20px;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.nav-item:hover {
  background-color: #ffe4b5;
  transform: translateY(-2px);
}

.nav-item.active {
  background-color: #ffe4b5;
}

.nav-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
}

.home-icon {
  background-color: #add8e6;
}

.paws-icon {
  background-color: #f5deb3;
}

.shop-icon {
  background-color: #ffdab9;
}

.user-icon {
  background-color: #f5deb3;
}

.nav-text {
  font-size: 1.2rem;
  font-weight: bold;
  color: #5c3a21;
}

.search-section {
  display: flex;
  align-items: center;
}

.search-box {
  display: flex;
  align-items: center;
  background-color: #f5deb3;
  padding: 12px 20px;
  border-radius: 25px;
  gap: 10px;
}

.search-icon {
  font-size: 1.5rem;
  color: #8b7355;
}

.search-input {
  border: none;
  background: transparent;
  font-size: 1.1rem;
  color: #5c3a21;
  width: 250px;
  outline: none;
}

.search-input::placeholder {
  color: #a0826d;
}

@media (max-width: 1200px) {
  .nav-container {
    flex-wrap: wrap;
    gap: 20px;
  }
  
  .nav-menu {
    order: 3;
    width: 100%;
    justify-content: center;
  }
  
  .logo-section,
  .search-section {
    order: 1;
  }
}

@media (max-width: 768px) {
  .navbar {
    padding: 15px 20px;
  }
  
  .logo-icon {
    width: 60px;
    height: 60px;
  }
  
  .logo-text {
    font-size: 1.8rem;
  }
  
  .nav-menu {
    gap: 10px;
  }
  
  .nav-item {
    padding: 8px 12px;
  }
  
  .nav-icon {
    width: 45px;
    height: 45px;
    font-size: 1.5rem;
  }
  
  .nav-text {
    font-size: 0.9rem;
  }
  
  .search-input {
    width: 150px;
  }
}
</style>
