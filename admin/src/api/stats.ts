import request from '@/utils/request'

export interface Stats {
  user_count: number
  pet_count: number
  product_count: number
  order_count: number
  video_count: number
}

export interface SummaryStats {
  total_users: number
  total_pets: number
  total_products: number
  total_orders: number
  total_videos: number
  featured_pets: number
  featured_products: number
  pending_orders: number
  paid_orders: number
  total_sales: number
  pending_videos: number
}

export interface OrderDistributionItem {
  name: string
  value: number
}

export interface DataComparisonItem {
  name: string
  value: number
}

export interface TrendData {
  dates: string[]
  users: number[]
  orders: number[]
  pets?: number[]
  videos?: number[]
  sales: number[]
}

export interface DashboardStats {
  basic: Stats
  summary: SummaryStats
  order_distribution: OrderDistributionItem[]
  data_comparison: DataComparisonItem[]
  daily_trend: TrendData
  monthly_trend: TrendData
}

export const getStats = () => {
  return request<Stats>({
    url: '/stats',
    method: 'get'
  })
}

export const getSummaryStats = () => {
  return request<SummaryStats>({
    url: '/stats/summary',
    method: 'get'
  })
}

export const getOrderDistribution = () => {
  return request<OrderDistributionItem[]>({
    url: '/stats/order-distribution',
    method: 'get'
  })
}

export const getDataComparison = () => {
  return request<DataComparisonItem[]>({
    url: '/stats/data-comparison',
    method: 'get'
  })
}

export const getDailyTrend = (days: number = 7) => {
  return request<TrendData>({
    url: '/stats/daily-trend',
    method: 'get',
    params: { days }
  })
}

export const getMonthlyTrend = (months: number = 6) => {
  return request<TrendData>({
    url: '/stats/monthly-trend',
    method: 'get',
    params: { months }
  })
}

export const getDashboardStats = () => {
  return request<DashboardStats>({
    url: '/stats/dashboard',
    method: 'get'
  })
}
