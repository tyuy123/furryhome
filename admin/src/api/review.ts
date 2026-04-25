import request from '@/utils/request'

export interface ProductReview {
  id: number
  order_id: number
  product_id: number
  product_name?: string
  product_image?: string
  user_id: number
  user_name?: string
  user_avatar?: string
  rating: number
  content?: string
  images: string[]
  is_anonymous: boolean
  is_visible: boolean
  is_deleted: boolean
  like_count: number
  reply_count: number
  created_at?: string
  updated_at?: string
  has_follow: boolean
  follow_content?: string
  follow_images: string[]
  follow_created_at?: string
}

export interface ReviewListParams {
  skip?: number
  limit?: number
  product_id?: number
  user_name?: string
  rating?: number
  is_visible?: boolean
  is_deleted?: boolean
}

export const getReviewList = (params: ReviewListParams = {}): Promise<ProductReview[]> => {
  return request({
    url: '/reviews',
    method: 'get',
    params
  })
}

export const getReviewById = (id: number): Promise<ProductReview> => {
  return request({
    url: `/reviews/${id}`,
    method: 'get'
  })
}

export const toggleReviewVisible = (id: number): Promise<{ id: number; is_visible: boolean }> => {
  return request({
    url: `/reviews/${id}/toggle-visible`,
    method: 'post'
  })
}

export const deleteReview = (id: number): Promise<{ id: number; is_deleted: boolean }> => {
  return request({
    url: `/reviews/${id}`,
    method: 'delete'
  })
}

export const restoreReview = (id: number): Promise<{ id: number; is_deleted: boolean }> => {
  return request({
    url: `/reviews/${id}/restore`,
    method: 'get'
  })
}
