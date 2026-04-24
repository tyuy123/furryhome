import request from '@/utils/request'

export interface Order {
  id: number
  order_no: string
  user_id: number
  user_name?: string
  user_nickname?: string
  product_id: number
  product_name: string
  product_image?: string
  product_price: number
  quantity: number
  total_amount: number
  status: string
  receiver_name?: string
  receiver_phone?: string
  receiver_address?: string
  paid_at?: string
  shipped_at?: string
  completed_at?: string
  created_at?: string
  updated_at?: string
}

export interface OrderListParams {
  page?: number
  limit?: number
  order_id?: number
  order_no?: string
  user_name?: string
  product_name?: string
  min_amount?: number
  max_amount?: number
  status?: string
  start_date?: string
  end_date?: string
}

export const getOrderList = (params?: OrderListParams) => {
  return request<Order[]>({
    url: '/orders',
    method: 'get',
    params
  })
}

export const getOrderById = (id: number) => {
  return request<Order>({
    url: `/orders/${id}`,
    method: 'get'
  })
}

export const shipOrder = (id: number) => {
  return request<{ status: string; message: string }>({
    url: `/orders/${id}/ship`,
    method: 'post'
  })
}

export const cancelOrder = (id: number) => {
  return request<{ status: string; message: string }>({
    url: `/orders/${id}/cancel`,
    method: 'post'
  })
}
