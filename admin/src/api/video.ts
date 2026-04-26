import request from '@/utils/request'

export interface Video {
  id: number
  title: string
  description?: string
  video_url: string
  thumbnail_url?: string
  user_id: number
  pet_id?: number
  status: 'pending' | 'approved' | 'rejected'
  review_comment?: string
  review_by?: number
  reviewed_at?: string
  likes_count: number
  views_count: number
  duration: number
  file_size: number
  created_at: string
  updated_at: string
  user?: {
    id: number
    username: string
    nickname?: string
    avatar_url?: string
  }
}

export interface VideoComment {
  id: number
  video_id: number
  user_id: number
  parent_id: number | null
  reply_to_user_id: number | null
  content: string
  likes_count: number
  dislikes_count: number
  created_at: string
  user?: {
    id: number
    username: string
    nickname?: string
    avatar_url?: string
  }
  reply_to_user?: {
    id: number
    username: string
    nickname?: string
    avatar_url?: string
  }
  video?: {
    id: number
    title: string
    thumbnail_url?: string
  }
}

export interface VideoListParams {
  skip?: number
  limit?: number
  status?: string
}

export interface VideoReviewParams {
  review_comment?: string
}

export interface VideoCommentListParams {
  skip?: number
  limit?: number
  video_id?: number
}

export const getVideoList = (params?: VideoListParams) => {
  return request<Video[]>({
    url: '/videos/review',
    method: 'get',
    params
  })
}

export const getVideoById = (id: number) => {
  return request<Video>({
    url: `/videos/${id}`,
    method: 'get'
  })
}

export const approveVideo = (id: number, data?: VideoReviewParams) => {
  return request<Video>({
    url: `/videos/${id}/approve`,
    method: 'post',
    data
  })
}

export const rejectVideo = (id: number, data?: VideoReviewParams) => {
  return request<Video>({
    url: `/videos/${id}/reject`,
    method: 'post',
    data
  })
}

export const getVideoCommentList = (params?: VideoCommentListParams) => {
  return request<VideoComment[]>({
    url: '/videos/comments/all',
    method: 'get',
    params
  })
}

export const deleteVideoComment = (id: number) => {
  return request({
    url: `/videos/comments/${id}`,
    method: 'delete'
  })
}
