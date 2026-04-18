<template>
  <div class="dashboard">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
              <el-icon :size="30"><User /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.userCount }}</div>
              <div class="stats-label">用户总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
              <el-icon :size="30"><Picture /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.petCount }}</div>
              <div class="stats-label">宠物图片</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
              <el-icon :size="30"><ShoppingCart /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.productCount }}</div>
              <div class="stats-label">商品总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
              <el-icon :size="30"><Notebook /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.orderCount }}</div>
              <div class="stats-label">订单总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最新宠物图片</span>
              <el-button type="primary" link @click="$router.push('/pets')">查看更多</el-button>
            </div>
          </template>
          <el-table :data="recentPets" style="width: 100%">
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="name" label="名称" />
            <el-table-column prop="likes_count" label="点赞" width="100" />
            <el-table-column prop="comments_count" label="评论" width="100" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.is_featured ? 'success' : 'info'">
                  {{ row.is_featured ? '精选' : '普通' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" width="180">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最新商品</span>
              <el-button type="primary" link @click="$router.push('/products')">查看更多</el-button>
            </div>
          </template>
          <el-table :data="recentProducts" style="width: 100%">
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="name" label="名称" />
            <el-table-column prop="price" label="价格" width="120">
              <template #default="{ row }">
                ¥{{ row.price }}
              </template>
            </el-table-column>
            <el-table-column prop="stock" label="库存" width="80" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.is_active ? 'success' : 'danger'">
                  {{ row.is_active ? '上架' : '下架' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" width="180">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt-20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>快捷操作</span>
          </template>
          <el-row :gutter="20">
            <el-col :span="3">
              <div class="action-card" @click="$router.push('/users')">
                <el-icon :size="40" color="#409eff"><User /></el-icon>
                <span>用户管理</span>
              </div>
            </el-col>
            <el-col :span="3">
              <div class="action-card" @click="$router.push('/pets')">
                <el-icon :size="40" color="#f5576c"><Picture /></el-icon>
                <span>宠物管理</span>
              </div>
            </el-col>
            <el-col :span="3">
              <div class="action-card" @click="$router.push('/products')">
                <el-icon :size="40" color="#4facfe"><ShoppingCart /></el-icon>
                <span>商品管理</span>
              </div>
            </el-col>
            <el-col :span="3">
              <div class="action-card" @click="$router.push('/orders')">
                <el-icon :size="40" color="#43e97b"><Notebook /></el-icon>
                <span>订单管理</span>
              </div>
            </el-col>
            <el-col :span="3">
              <div class="action-card" @click="$router.push('/settings')">
                <el-icon :size="40" color="#e6a23c"><Setting /></el-icon>
                <span>系统设置</span>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { pet, product, stats as statsApi } from '@/api'
import {
  User,
  Picture,
  ShoppingCart,
  Notebook,
  Setting
} from '@element-plus/icons-vue'

interface Stats {
  userCount: number
  petCount: number
  productCount: number
  orderCount: number
}

const stats = ref<Stats>({
  userCount: 0,
  petCount: 0,
  productCount: 0,
  orderCount: 0
})

const recentPets = ref<any[]>([])
const recentProducts = ref<any[]>([])

const formatDate = (dateStr: string) => {
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const fetchStats = async () => {
  try {
    const result = await statsApi.getStats()
    stats.value = {
      userCount: result.user_count,
      petCount: result.pet_count,
      productCount: result.product_count,
      orderCount: result.order_count
    }
  } catch (error) {
    console.error('获取统计数据失败:', error)
    stats.value = {
      userCount: 0,
      petCount: 0,
      productCount: 0,
      orderCount: 0
    }
  }
}

const fetchRecentPets = async () => {
  try {
    const pets = await pet.getFeaturedPets(5)
    recentPets.value = pets.slice(0, 5)
  } catch (error) {
    console.error('获取宠物数据失败:', error)
    recentPets.value = [
      { id: 1, name: '暂无数据', likes_count: 0, comments_count: 0, is_featured: 1, created_at: new Date().toISOString() }
    ]
  }
}

const fetchRecentProducts = async () => {
  try {
    const products = await product.getFeaturedProducts(5)
    recentProducts.value = products.slice(0, 5)
  } catch (error) {
    console.error('获取商品数据失败:', error)
    recentProducts.value = [
      { id: 1, name: '暂无数据', price: 0, stock: 0, is_active: 1, created_at: new Date().toISOString() }
    ]
  }
}

onMounted(() => {
  fetchStats()
  fetchRecentPets()
  fetchRecentProducts()
})
</script>

<style scoped lang="css">
.dashboard {
  padding: 0;
}

.stats-row {
  margin-bottom: 20px;
}

.stats-card {
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.stats-content {
  display: flex;
  align-items: center;
}

.stats-icon {
  width: 80px;
  height: 80px;
  border-radius: 12px;
  display: flex;
  justify-content: center;
  align-items: center;
  color: #fff;
}

.stats-info {
  margin-left: 20px;
}

.stats-value {
  font-size: 32px;
  font-weight: bold;
  color: #303133;
}

.stats-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.action-card {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 20px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.action-card:hover {
  background-color: #f5f7fa;
  transform: translateY(-2px);
}

.action-card span {
  margin-top: 10px;
  font-size: 14px;
  color: #606266;
}
</style>
