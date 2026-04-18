<template>
  <div class="orders-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>订单管理</span>
          <div class="header-actions">
            <el-select
              v-model="filterStatus"
              placeholder="订单状态"
              style="width: 120px; margin-right: 10px;"
              clearable
              @change="handleFilter"
            >
              <el-option value="pending" label="待付款" />
              <el-option value="paid" label="已付款" />
              <el-option value="shipped" label="已发货" />
              <el-option value="completed" label="已完成" />
              <el-option value="cancelled" label="已取消" />
            </el-select>
            <el-date-picker
              v-model="filterDate"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              style="width: 240px; margin-right: 10px;"
              @change="handleFilter"
            />
            <el-button type="primary" @click="handleSearch">
              <el-icon><Search /></el-icon>
              搜索
            </el-button>
          </div>
        </div>
      </template>

      <el-table :data="orderList" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="订单ID" width="150" />
        <el-table-column prop="user_name" label="用户" width="100" />
        <el-table-column label="商品信息" min-width="200">
          <template #default="{ row }">
            <div class="product-info">
              <el-avatar :size="50" :src="row.product_image" shape="square" />
              <div class="product-detail">
                <div class="product-name">{{ row.product_name }}</div>
                <div class="product-price">¥{{ row.price }} x {{ row.quantity }}</div>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="total_amount" label="订单金额" width="120">
          <template #default="{ row }">
            <span style="color: #f5576c; font-weight: bold;">
              ¥{{ row.total_amount }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="订单状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">
              详情
            </el-button>
            <el-button
              v-if="row.status === 'paid'"
              type="warning"
              link
              @click="handleShip(row)"
            >
              发货
            </el-button>
            <el-button
              v-if="row.status === 'pending'"
              type="danger"
              link
              @click="handleCancel(row)"
            >
              取消
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        style="margin-top: 20px; text-align: right;"
      />
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      title="订单详情"
      width="600px"
    >
      <el-descriptions :column="2" border v-if="currentOrder">
        <el-descriptions-item label="订单ID">{{ currentOrder.id }}</el-descriptions-item>
        <el-descriptions-item label="用户">
          <el-tag>{{ currentOrder.user_name }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="商品名称">{{ currentOrder.product_name }}</el-descriptions-item>
        <el-descriptions-item label="商品单价">¥{{ currentOrder.price }}</el-descriptions-item>
        <el-descriptions-item label="购买数量">{{ currentOrder.quantity }}</el-descriptions-item>
        <el-descriptions-item label="订单金额">
          <span style="color: #f5576c; font-weight: bold;">
            ¥{{ currentOrder.total_amount }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="订单状态">
          <el-tag :type="getStatusType(currentOrder.status)">
            {{ getStatusText(currentOrder.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDate(currentOrder.created_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="收货地址" :span="2">
          {{ currentOrder.address || '暂无' }}
        </el-descriptions-item>
        <el-descriptions-item label="联系电话" :span="2">
          {{ currentOrder.phone || '暂无' }}
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="dialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const filterStatus = ref<string | undefined>()
const filterDate = ref<[Date, Date] | undefined>()
const dialogVisible = ref(false)

const orderList = ref<any[]>([])
const currentOrder = ref<any>(null)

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

const getStatusType = (status: string) => {
  const typeMap: Record<string, string> = {
    pending: 'warning',
    paid: 'primary',
    shipped: 'info',
    completed: 'success',
    cancelled: 'danger'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status: string) => {
  const textMap: Record<string, string> = {
    pending: '待付款',
    paid: '已付款',
    shipped: '已发货',
    completed: '已完成',
    cancelled: '已取消'
  }
  return textMap[status] || status
}

const fetchOrderList = async () => {
  loading.value = true
  try {
    orderList.value = [
      {
        id: 'FH202403200001',
        user_name: '花花',
        product_name: '舒适猫窝',
        product_image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cozy%20soft%20cat%20bed%20round%20shape&image_size=square',
        price: 45.00,
        quantity: 2,
        total_amount: 90.00,
        status: 'paid',
        created_at: '2024-03-20T10:30:00',
        address: '北京市朝阳区xxx街道xxx号',
        phone: '138****8888'
      },
      {
        id: 'FH202403190002',
        user_name: 'Lily',
        product_name: '营养狗粮',
        product_image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=premium%20dog%20food%20bag%20with%20dog%20image&image_size=square',
        price: 29.99,
        quantity: 3,
        total_amount: 89.97,
        status: 'shipped',
        created_at: '2024-03-19T15:20:00',
        address: '上海市浦东新区xxx路xxx号',
        phone: '139****6666'
      },
      {
        id: 'FH202403180003',
        user_name: '小仓鼠',
        product_name: '互动玩具',
        product_image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20toys%20balls%20and%20chew%20toys&image_size=square',
        price: 18.50,
        quantity: 5,
        total_amount: 92.50,
        status: 'completed',
        created_at: '2024-03-18T09:15:00',
        address: '广州市天河区xxx大道xxx号',
        phone: '137****5555'
      },
      {
        id: 'FH202403170004',
        user_name: '花花',
        product_name: '猫咪零食',
        product_image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cat%20treats%20snacks%20in%20packaging&image_size=square',
        price: 15.80,
        quantity: 10,
        total_amount: 158.00,
        status: 'pending',
        created_at: '2024-03-17T14:45:00',
        address: '北京市朝阳区xxx街道xxx号',
        phone: '138****8888'
      },
      {
        id: 'FH202403160005',
        user_name: 'Lily',
        product_name: '宠物牵引绳',
        product_image: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20leash%20and%20collar&image_size=square',
        price: 25.00,
        quantity: 1,
        total_amount: 25.00,
        status: 'cancelled',
        created_at: '2024-03-16T11:30:00',
        address: '上海市浦东新区xxx路xxx号',
        phone: '139****6666'
      }
    ]
    total.value = 5
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  currentPage.value = 1
  fetchOrderList()
}

const handleSearch = () => {
  currentPage.value = 1
  fetchOrderList()
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  fetchOrderList()
}

const handleCurrentChange = (page: number) => {
  currentPage.value = page
  fetchOrderList()
}

const handleView = (row: any) => {
  currentOrder.value = row
  dialogVisible.value = true
}

const handleShip = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要发货吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    row.status = 'shipped'
    ElMessage.success('发货成功')
  } catch {
    // 用户取消
  }
}

const handleCancel = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要取消该订单吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    row.status = 'cancelled'
    ElMessage.success('订单已取消')
  } catch {
    // 用户取消
  }
}

onMounted(() => {
  fetchOrderList()
})
</script>

<style scoped lang="css">
.orders-page {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  align-items: center;
}

.product-info {
  display: flex;
  align-items: center;
}

.product-detail {
  margin-left: 12px;
}

.product-name {
  font-size: 14px;
  color: #303133;
  margin-bottom: 4px;
}

.product-price {
  font-size: 12px;
  color: #909399;
}
</style>
