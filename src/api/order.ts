import request from '@/utils/request'
import type { Order, OrderParams, CreateOrderParams } from '@/types'

export const getOrders = (params: OrderParams = {}): Promise<Order[]> => {
  return request({
    url: '/orders/my/list',
    method: 'get',
    params
  })
}

export const getOrderById = (id: number | string): Promise<Order> => {
  return request({
    url: `/orders/my/${id}`,
    method: 'get'
  })
}

export const createOrder = (data: CreateOrderParams): Promise<Order> => {
  return request({
    url: '/orders/create',
    method: 'post',
    data
  })
}

export const cancelOrder = (orderId: number | string): Promise<Order> => {
  return request({
    url: `/orders/my/${orderId}/cancel`,
    method: 'post'
  })
}

export const payOrder = (orderId: number | string): Promise<Order> => {
  return request({
    url: `/orders/my/${orderId}/pay`,
    method: 'post'
  })
}

export const confirmOrder = (orderId: number | string): Promise<Order> => {
  return request({
    url: `/orders/my/${orderId}/confirm`,
    method: 'post'
  })
}
