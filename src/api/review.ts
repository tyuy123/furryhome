import request from '@/utils/request'
import type { ProductReview, ReviewCreateParams, ProductRatingStats, FollowReviewCreateParams } from '@/types'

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

export const checkCanFollowReview = (reviewId: number): Promise<{
  can_follow: boolean
  message: string
  has_follow: boolean
}> => {
  return request({
    url: '/reviews/check-follow',
    method: 'get',
    params: { review_id: reviewId }
  })
}

export const createFollowReview = (data: FollowReviewCreateParams) => {
  return request({
    url: '/reviews/follow',
    method: 'post',
    data
  })
}
