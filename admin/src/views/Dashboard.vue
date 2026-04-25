<template>
  <div class="dashboard">
    <el-row :gutter="20" class="stats-row">
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon stats-icon-purple">
              <el-icon :size="30"><User /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ dashboardData.basic?.user_count || 0 }}</div>
              <div class="stats-label">注册用户</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon stats-icon-pink">
              <el-icon :size="30"><Picture /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ dashboardData.basic?.pet_count || 0 }}</div>
              <div class="stats-label">宠物图片</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon stats-icon-blue">
              <el-icon :size="30"><VideoCamera /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ dashboardData.basic?.video_count || 0 }}</div>
              <div class="stats-label">视频数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon stats-icon-green">
              <el-icon :size="30"><ShoppingCart /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ dashboardData.basic?.order_count || 0 }}</div>
              <div class="stats-label">订单总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon stats-icon-orange">
              <el-icon :size="30"><Money /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">¥{{ formatNumber(dashboardData.summary?.total_sales || 0) }}</div>
              <div class="stats-label">销售总额</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
          <div class="stats-content">
            <div class="stats-icon stats-icon-warning">
              <el-icon :size="30"><Warning /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ dashboardData.summary?.pending_videos || 0 }}</div>
              <div class="stats-label">待审核视频</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :xs="24" :sm="24" :md="24" :lg="16">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>近7天数据趋势</span>
              <el-radio-group v-model="trendType" size="small" @change="updateTrendChart">
                <el-radio-button value="all">综合</el-radio-button>
                <el-radio-button value="users">用户</el-radio-button>
                <el-radio-button value="orders">订单</el-radio-button>
                <el-radio-button value="sales">销售额</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="trendChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="24" :md="24" :lg="8">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <span>订单状态分布</span>
          </template>
          <div ref="pieChartRef" class="chart-container pie-chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :xs="24" :sm="24" :md="24" :lg="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <span>数据对比分析</span>
          </template>
          <div ref="barChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="24" :md="24" :lg="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>月度销售趋势</span>
              <el-radio-group v-model="monthlyView" size="small" @change="updateMonthlyChart">
                <el-radio-button value="orders">订单数</el-radio-button>
                <el-radio-button value="sales">销售额</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="monthlyChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :xs="24" :sm="24" :md="24" :lg="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <span>近7天用户增长</span>
          </template>
          <div ref="areaChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="24" :md="24" :lg="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <span>数据概览</span>
          </template>
          <div class="overview-list">
            <div class="overview-item">
              <div class="overview-label">精选宠物</div>
              <div class="overview-value">{{ dashboardData.summary?.featured_pets || 0 }}</div>
              <div class="overview-bar">
                <div 
                  class="overview-bar-fill"
                  :style="{ width: getPercentage(dashboardData.summary?.featured_pets, dashboardData.basic?.pet_count) }"
                ></div>
              </div>
            </div>
            <div class="overview-item">
              <div class="overview-label">精选商品</div>
              <div class="overview-value">{{ dashboardData.summary?.featured_products || 0 }}</div>
              <div class="overview-bar">
                <div 
                  class="overview-bar-fill"
                  :style="{ width: getPercentage(dashboardData.summary?.featured_products, dashboardData.summary?.total_products) }"
                ></div>
              </div>
            </div>
            <div class="overview-item">
              <div class="overview-label">待付款订单</div>
              <div class="overview-value">{{ dashboardData.summary?.pending_orders || 0 }}</div>
              <div class="overview-bar">
                <div 
                  class="overview-bar-fill overview-bar-warning"
                  :style="{ width: getPercentage(dashboardData.summary?.pending_orders, dashboardData.basic?.order_count) }"
                ></div>
              </div>
            </div>
            <div class="overview-item">
              <div class="overview-label">已付款订单</div>
              <div class="overview-value">{{ dashboardData.summary?.paid_orders || 0 }}</div>
              <div class="overview-bar">
                <div 
                  class="overview-bar-fill overview-bar-success"
                  :style="{ width: getPercentage(dashboardData.summary?.paid_orders, dashboardData.basic?.order_count) }"
                ></div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import * as echarts from 'echarts'
import { stats as statsApi, type DashboardStats, type TrendData } from '@/api'
import {
  User,
  Picture,
  VideoCamera,
  ShoppingCart,
  Money,
  Warning
} from '@element-plus/icons-vue'

const dashboardData = ref<DashboardStats>({
  basic: { user_count: 0, pet_count: 0, product_count: 0, order_count: 0, video_count: 0 },
  summary: {
    total_users: 0,
    total_pets: 0,
    total_products: 0,
    total_orders: 0,
    total_videos: 0,
    featured_pets: 0,
    featured_products: 0,
    pending_orders: 0,
    paid_orders: 0,
    total_sales: 0,
    pending_videos: 0
  },
  order_distribution: [],
  data_comparison: [],
  daily_trend: { dates: [], users: [], orders: [], sales: [] },
  monthly_trend: { dates: [], users: [], orders: [], sales: [] }
})

const trendType = ref('all')
const monthlyView = ref('orders')

const trendChartRef = ref<HTMLElement>()
const pieChartRef = ref<HTMLElement>()
const barChartRef = ref<HTMLElement>()
const monthlyChartRef = ref<HTMLElement>()
const areaChartRef = ref<HTMLElement>()

let trendChart: echarts.ECharts | null = null
let pieChart: echarts.ECharts | null = null
let barChart: echarts.ECharts | null = null
let monthlyChart: echarts.ECharts | null = null
let areaChart: echarts.ECharts | null = null

const colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc']

const formatNumber = (num: number) => {
  if (num >= 10000) {
    return (num / 10000).toFixed(2) + '万'
  }
  return num.toLocaleString()
}

const getPercentage = (value: number | undefined, total: number | undefined) => {
  if (!value || !total) return '0%'
  const percent = (value / total) * 100
  return Math.min(percent, 100) + '%'
}

const fetchDashboardData = async () => {
  try {
    const data = await statsApi.getDashboardStats()
    dashboardData.value = data
    renderCharts()
  } catch (error) {
    console.error('获取仪表盘数据失败:', error)
  }
}

const renderCharts = () => {
  renderTrendChart()
  renderPieChart()
  renderBarChart()
  renderMonthlyChart()
  renderAreaChart()
}

const renderTrendChart = () => {
  if (!trendChartRef.value) return
  
  if (!trendChart) {
    trendChart = echarts.init(trendChartRef.value)
  }
  
  const trend = dashboardData.value.daily_trend
  const dates = trend.dates.map(d => d.slice(5))
  
  let series: echarts.SeriesOption[] = []
  
  if (trendType.value === 'all') {
    series = [
      {
        name: '新增用户',
        type: 'line',
        data: trend.users,
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: { width: 3 },
        emphasis: { focus: 'series' }
      },
      {
        name: '新增订单',
        type: 'line',
        data: trend.orders,
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: { width: 3 },
        emphasis: { focus: 'series' }
      }
    ]
  } else if (trendType.value === 'users') {
    series = [{
      name: '新增用户',
      type: 'line',
      data: trend.users,
      smooth: true,
      areaStyle: { opacity: 0.3 },
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: { width: 4 }
    }]
  } else if (trendType.value === 'orders') {
    series = [{
      name: '新增订单',
      type: 'line',
      data: trend.orders,
      smooth: true,
      areaStyle: { opacity: 0.3, color: '#91cc75' },
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: { width: 4, color: '#91cc75' },
      itemStyle: { color: '#91cc75' }
    }]
  } else if (trendType.value === 'sales') {
    series = [{
      name: '销售额',
      type: 'bar',
      data: trend.sales,
      barWidth: '50%',
      itemStyle: {
        borderRadius: [4, 4, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#fac858' },
          { offset: 1, color: '#ee6666' }
        ])
      }
    }]
  }
  
  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
      borderWidth: 1,
      textStyle: { color: '#333' },
      axisPointer: { type: 'cross' }
    },
    legend: {
      data: trendType.value === 'all' ? ['新增用户', '新增订单'] : [],
      top: 10
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates,
      boundaryGap: trendType.value === 'sales',
      axisLine: { lineStyle: { color: '#ddd' } },
      axisLabel: { color: '#666' }
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: { color: '#666' }
    },
    series: series,
    animationDuration: 1500,
    animationEasing: 'cubicOut'
  }
  
  trendChart.setOption(option)
}

const renderPieChart = () => {
  if (!pieChartRef.value) return
  
  if (!pieChart) {
    pieChart = echarts.init(pieChartRef.value)
  }
  
  const data = dashboardData.value.order_distribution
  const hasData = data.some(item => item.value > 0)
  
  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
      borderWidth: 1,
      textStyle: { color: '#333' }
    },
    legend: {
      orient: 'vertical',
      left: 'center',
      bottom: 0,
      itemWidth: 10,
      itemHeight: 10,
      textStyle: { color: '#666' }
    },
    series: [
      {
        name: '订单状态',
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['50%', '40%'],
        avoidLabelOverlap: true,
        itemStyle: {
          borderRadius: 8,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: hasData,
          formatter: '{b}\n{d}%',
          color: '#666'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          },
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.2)'
          }
        },
        labelLine: {
          show: hasData
        },
        data: hasData ? data : [{ name: '暂无数据', value: 1 }],
        color: hasData ? undefined : ['#ddd']
      }
    ],
    animationDuration: 1500,
    animationEasing: 'elasticOut'
  }
  
  pieChart.setOption(option)
}

const renderBarChart = () => {
  if (!barChartRef.value) return
  
  if (!barChart) {
    barChart = echarts.init(barChartRef.value)
  }
  
  const data = dashboardData.value.data_comparison
  
  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
      borderWidth: 1,
      textStyle: { color: '#333' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: data.map(d => d.name),
      axisLine: { lineStyle: { color: '#ddd' } },
      axisLabel: { color: '#666' }
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: { color: '#666' }
    },
    series: [
      {
        name: '数量',
        type: 'bar',
        data: data.map((d, index) => ({
          value: d.value,
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: colors[index % colors.length] },
              { offset: 1, color: colors[(index + 1) % colors.length] }
            ]),
            borderRadius: [4, 4, 0, 0]
          }
        })),
        barWidth: '50%',
        label: {
          show: true,
          position: 'top',
          color: '#666'
        }
      }
    ],
    animationDuration: 1500,
    animationEasing: 'elasticOut'
  }
  
  barChart.setOption(option)
}

const renderMonthlyChart = () => {
  if (!monthlyChartRef.value) return
  
  if (!monthlyChart) {
    monthlyChart = echarts.init(monthlyChartRef.value)
  }
  
  const trend = dashboardData.value.monthly_trend
  const data = monthlyView.value === 'orders' ? trend.orders : trend.sales
  const name = monthlyView.value === 'orders' ? '订单数' : '销售额'
  
  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
      borderWidth: 1,
      textStyle: { color: '#333' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: trend.dates,
      axisLine: { lineStyle: { color: '#ddd' } },
      axisLabel: { color: '#666' }
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: { color: '#666' }
    },
    series: [
      {
        name: name,
        type: 'line',
        data: data,
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: {
          width: 4,
          color: monthlyView.value === 'orders' ? '#5470c6' : '#ee6666'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: monthlyView.value === 'orders' ? 'rgba(84, 112, 198, 0.4)' : 'rgba(238, 102, 102, 0.4)' },
            { offset: 1, color: monthlyView.value === 'orders' ? 'rgba(84, 112, 198, 0.1)' : 'rgba(238, 102, 102, 0.1)' }
          ])
        },
        itemStyle: {
          color: monthlyView.value === 'orders' ? '#5470c6' : '#ee6666'
        }
      }
    ],
    animationDuration: 1500,
    animationEasing: 'cubicOut'
  }
  
  monthlyChart.setOption(option)
}

const renderAreaChart = () => {
  if (!areaChartRef.value) return
  
  if (!areaChart) {
    areaChart = echarts.init(areaChartRef.value)
  }
  
  const trend = dashboardData.value.daily_trend
  
  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
      borderWidth: 1,
      textStyle: { color: '#333' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: trend.dates.map(d => d.slice(5)),
      axisLine: { lineStyle: { color: '#ddd' } },
      axisLabel: { color: '#666' }
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: { color: '#666' }
    },
    series: [
      {
        name: '新增用户',
        type: 'line',
        data: trend.users,
        smooth: true,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(84, 112, 198, 0.5)' },
            { offset: 1, color: 'rgba(84, 112, 198, 0.05)' }
          ])
        },
        symbol: 'circle',
        symbolSize: 10,
        lineStyle: {
          width: 4,
          color: '#5470c6'
        },
        itemStyle: {
          color: '#5470c6',
          borderWidth: 2,
          borderColor: '#fff'
        }
      }
    ],
    animationDuration: 1500,
    animationEasing: 'cubicOut'
  }
  
  areaChart.setOption(option)
}

const updateTrendChart = () => {
  renderTrendChart()
}

const updateMonthlyChart = () => {
  renderMonthlyChart()
}

const handleResize = () => {
  trendChart?.resize()
  pieChart?.resize()
  barChart?.resize()
  monthlyChart?.resize()
  areaChart?.resize()
}

onMounted(() => {
  fetchDashboardData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  pieChart?.dispose()
  barChart?.dispose()
  monthlyChart?.dispose()
  areaChart?.dispose()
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
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.08);
  border-radius: 12px;
  overflow: hidden;
}

.stats-card :deep(.el-card__body) {
  padding: 20px;
}

.stats-content {
  display: flex;
  align-items: center;
}

.stats-icon {
  width: 64px;
  height: 64px;
  border-radius: 16px;
  display: flex;
  justify-content: center;
  align-items: center;
  color: #fff;
}

.stats-icon-purple {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stats-icon-pink {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stats-icon-blue {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stats-icon-green {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stats-icon-orange {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.stats-icon-warning {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stats-info {
  margin-left: 16px;
  flex: 1;
}

.stats-value {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  line-height: 1.2;
}

.stats-label {
  font-size: 13px;
  color: #909399;
  margin-top: 6px;
}

.chart-row {
  margin-bottom: 20px;
}

.chart-card {
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.08);
  border-radius: 12px;
  overflow: hidden;
}

.chart-card :deep(.el-card__header) {
  border-bottom: 1px solid #f0f0f0;
  padding: 16px 20px;
}

.chart-card :deep(.el-card__body) {
  padding: 16px 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header span {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}

.chart-container {
  width: 100%;
  height: 320px;
}

.pie-chart {
  height: 320px;
}

.overview-list {
  padding: 8px 0;
}

.overview-item {
  padding: 16px 0;
  border-bottom: 1px solid #f0f0f0;
}

.overview-item:last-child {
  border-bottom: none;
}

.overview-label {
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
}

.overview-value {
  font-size: 20px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 12px;
}

.overview-bar {
  height: 8px;
  background-color: #f0f0f0;
  border-radius: 4px;
  overflow: hidden;
}

.overview-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
  border-radius: 4px;
  transition: width 1s ease;
}

.overview-bar-warning {
  background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%);
}

.overview-bar-success {
  background: linear-gradient(90deg, #43e97b 0%, #38f9d7 100%);
}

@media (max-width: 1200px) {
  .stats-card {
    margin-bottom: 16px;
  }
}

@media (max-width: 768px) {
  .chart-container {
    height: 280px;
  }
  
  .pie-chart {
    height: 280px;
  }
  
  .stats-value {
    font-size: 24px;
  }
  
  .stats-icon {
    width: 56px;
    height: 56px;
  }
}
</style>
