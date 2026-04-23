import request from '@/utils/request'

export interface Stats {
  user_count: number
  pet_count: number
  product_count: number
  order_count: number
}

export interface SummaryStats {
  total_users: number
  total_pets: number
  total_products: number
  total_orders: number
  featured_pets: number
  featured_products: number
  pending_orders: number
  paid_orders: number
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
