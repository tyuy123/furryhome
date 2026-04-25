import request from '@/utils/request'
import type { ProductReview, ReviewCreateParams, ProductRatingStats } from '@/types'

export const getPendingReviews = (params: {
  page: number
  page_size: number
}) => {
  return request({
    url: '/reviews/pending',
    method: 'get',
    params
  })
}

export const getProductReviews = (productId: number, params: {
  page: number
  page_size: number
}) => {
  return request({
    url: `/reviews/product/${productId}`,
    method: 'get',
    params
  })
}

export const getProductRatingStats = (productId: number): Promise<ProductRatingStats> => {
  return request({
    url: `/reviews/product/${productId}/stats`,
    method: 'get'
  })
}

export const getMyReviews = (params: {
  page: number
  page_size: number
}) => {
  return request({
    url: '/reviews/my',
    method: 'get',
    params
  })
}

export const getOrderReview = (orderId: number) => {
  return request({
    url: `/reviews/order/${orderId}`,
    method: 'get'
  })
}

export const createReview = (data: ReviewCreateParams) => {
  return request({
    url: '/reviews',
    method: 'post',
    data
  })
}

export const checkCanReview = (orderId: number): Promise<{
  can_review: boolean
  message: string
}> => {
  return request({
    url: '/reviews/check',
    method: 'get',
    params: { order_id: orderId }
  })
}
