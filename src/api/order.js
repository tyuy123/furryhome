import request from '@/utils/request'

export const getOrders = (params = {}) => {
  return request({
    url: '/orders/my/list',
    method: 'get',
    params
  })
}

export const getOrderById = (id) => {
  return request({
    url: `/orders/my/${id}`,
    method: 'get'
  })
}

export const createOrder = (data) => {
  return request({
    url: '/orders/create',
    method: 'post',
    data
  })
}

export const cancelOrder = (orderId) => {
  return request({
    url: `/orders/my/${orderId}/cancel`,
    method: 'post'
  })
}

export const payOrder = (orderId) => {
  return request({
    url: `/orders/my/${orderId}/pay`,
    method: 'post'
  })
}

export const confirmOrder = (orderId) => {
  return request({
    url: `/orders/my/${orderId}/confirm`,
    method: 'post'
  })
}
