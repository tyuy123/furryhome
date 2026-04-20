<template>
  <div class="orders-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>订单管理</span>
        </div>
      </template>

      <el-form :inline="true" :model="filterForm" class="filter-form">
        <el-form-item label="订单号">
          <el-input
            v-model="filterForm.order_no"
            placeholder="请输入订单号"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="用户">
          <el-input
            v-model="filterForm.user_name"
            placeholder="用户名/昵称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="商品名称">
          <el-input
            v-model="filterForm.product_name"
            placeholder="商品名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="订单状态">
          <el-select
            v-model="filterForm.status"
            placeholder="请选择状态"
            clearable
            style="width: 120px;"
          >
            <el-option value="pending" label="待付款" />
            <el-option value="paid" label="已付款" />
            <el-option value="shipped" label="已发货" />
            <el-option value="completed" label="已完成" />
            <el-option value="cancelled" label="已取消" />
          </el-select>
        </el-form-item>
        <el-form-item label="订单金额">
          <el-input-number
            v-model="filterForm.min_amount"
            :min="0"
            placeholder="最小"
            style="width: 100px;"
          />
          <span class="amount-separator">~</span>
          <el-input-number
            v-model="filterForm.max_amount"
            :min="0"
            placeholder="最大"
            style="width: 100px;"
          />
        </el-form-item>
        <el-form-item label="创建时间">
          <el-date-picker
            v-model="filterForm.date_range"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="orderList" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="order_no" label="订单号" width="180" />
        <el-table-column prop="user_name" label="用户" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.user_name" size="small">{{ row.user_name }}</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="商品信息" min-width="200">
          <template #default="{ row }">
            <div class="product-info">
              <el-avatar :size="50" :src="row.product_image" shape="square" />
              <div class="product-detail">
                <div class="product-name">{{ row.product_name }}</div>
                <div class="product-price">¥{{ row.product_price }} x {{ row.quantity }}</div>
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
        <el-descriptions-item label="订单号">{{ currentOrder.order_no }}</el-descriptions-item>
        <el-descriptions-item label="用户">
          <el-tag>{{ currentOrder.user_name || '-' }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="订单状态">
          <el-tag :type="getStatusType(currentOrder.status)">
            {{ getStatusText(currentOrder.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="商品名称">{{ currentOrder.product_name }}</el-descriptions-item>
        <el-descriptions-item label="商品单价">¥{{ currentOrder.product_price }}</el-descriptions-item>
        <el-descriptions-item label="购买数量">{{ currentOrder.quantity }}</el-descriptions-item>
        <el-descriptions-item label="订单金额">
          <span style="color: #f5576c; font-weight: bold;">
            ¥{{ currentOrder.total_amount }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDate(currentOrder.created_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="支付时间">
          {{ formatDate(currentOrder.paid_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="发货时间">
          {{ formatDate(currentOrder.shipped_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="完成时间">
          {{ formatDate(currentOrder.completed_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="收货人" :span="2">
          {{ currentOrder.receiver_name || '暂无' }}
        </el-descriptions-item>
        <el-descriptions-item label="联系电话" :span="2">
          {{ currentOrder.receiver_phone || '暂无' }}
        </el-descriptions-item>
        <el-descriptions-item label="收货地址" :span="2">
          {{ currentOrder.receiver_address || '暂无' }}
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="dialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { order } from '@/api'
import type { Order } from '@/api/order'

const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)

const orderList = ref<Order[]>([])
const currentOrder = ref<Order | null>(null)

const filterForm = reactive({
  order_no: '',
  user_name: '',
  product_name: '',
  status: undefined as string | undefined,
  min_amount: undefined as number | undefined,
  max_amount: undefined as number | undefined,
  date_range: undefined as [string, string] | undefined
})

const formatDate = (dateStr: string | null | undefined) => {
  if (!dateStr) return '-'
  
  let date: Date
  
  if (typeof dateStr === 'string') {
    const parsed = new Date(dateStr)
    if (!isNaN(parsed.getTime())) {
      date = parsed
    } else {
      const formattedStr = dateStr.replace(' ', 'T')
      date = new Date(formattedStr)
    }
  } else {
    date = new Date(dateStr)
  }
  
  if (isNaN(date.getTime())) {
    return '-'
  }
  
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
    const params: Record<string, any> = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    }
    
    if (filterForm.order_no) {
      params.order_no = filterForm.order_no
    }
    if (filterForm.user_name) {
      params.user_name = filterForm.user_name
    }
    if (filterForm.product_name) {
      params.product_name = filterForm.product_name
    }
    if (filterForm.status) {
      params.status = filterForm.status
    }
    if (filterForm.min_amount !== undefined) {
      params.min_amount = filterForm.min_amount
    }
    if (filterForm.max_amount !== undefined) {
      params.max_amount = filterForm.max_amount
    }
    if (filterForm.date_range && filterForm.date_range.length === 2) {
      params.start_date = filterForm.date_range[0]
      params.end_date = filterForm.date_range[1]
    }
    
    const data = await order.getOrderList(params)
    orderList.value = data || []
    total.value = (data as any)?.total ?? data?.length ?? 0
  } catch (error) {
    console.error('获取订单列表失败:', error)
    ElMessage.error('获取订单列表失败')
    orderList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  fetchOrderList()
}

const handleReset = () => {
  filterForm.order_no = ''
  filterForm.user_name = ''
  filterForm.product_name = ''
  filterForm.status = undefined
  filterForm.min_amount = undefined
  filterForm.max_amount = undefined
  filterForm.date_range = undefined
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

const handleView = (row: Order) => {
  currentOrder.value = row
  dialogVisible.value = true
}

const handleShip = async (row: Order) => {
  try {
    await ElMessageBox.confirm('确定要发货吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await order.shipOrder(row.id)
    ElMessage.success('发货成功')
    fetchOrderList()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('发货失败:', error)
      ElMessage.error(error?.response?.data?.detail || '发货失败')
    }
  }
}

const handleCancel = async (row: Order) => {
  try {
    await ElMessageBox.confirm('确定要取消该订单吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await order.cancelOrder(row.id)
    ElMessage.success('订单已取消')
    fetchOrderList()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
      ElMessage.error(error?.response?.data?.detail || '取消订单失败')
    }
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

.filter-form {
  margin-bottom: 20px;
}

.amount-separator {
  margin: 0 8px;
  color: #909399;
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
