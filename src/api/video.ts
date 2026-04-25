import request from '@/utils/request'
import type { Video, VideoParams, VideoUploadParams, VideoReviewParams, VideoComment, VideoCommentParams, LikeResponse, CommentLikeResponse } from '@/types'

export const getVideos = (params: VideoParams = {}): Promise<Video[]> => {
  return request({
    url: '/videos',
    method: 'get',
    params
  })
}

export const getMyVideos = (params: VideoParams = {}): Promise<Video[]> => {
  return request({
    url: '/videos/my',
    method: 'get',
    params
  })
}

export const getVideoById = (id: number | string): Promise<Video> => {
  return request({
    url: `/videos/${id}`,
    method: 'get'
  })
}

export const uploadVideo = (
  file: File,
  thumbnailFile: File | null,
  params: VideoUploadParams
): Promise<{
  id: number
  title: string
  video_url: string
  thumbnail_url: string | null
  status: string
  message: string
}> => {
  const formData = new FormData()
  formData.append('file', file)
  if (thumbnailFile) {
    formData.append('thumbnail', thumbnailFile)
  }
  formData.append('title', params.title)
  if (params.description) {
    formData.append('description', params.description)
  }
  if (params.pet_id) {
    formData.append('pet_id', params.pet_id.toString())
  }
  
  return request({
    url: '/upload/video',
    method: 'post',
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    data: formData
  })
}

export const updateVideo = (
  id: number | string,
  data: { title?: string; description?: string }
): Promise<Video> => {
  return request({
    url: `/videos/${id}`,
    method: 'put',
    data
  })
}

export const deleteVideo = (id: number | string): Promise<void> => {
  return request({
    url: `/videos/${id}`,
    method: 'delete'
  })
}

export const likeVideo = (videoId: number | string): Promise<LikeResponse> => {
  return request({
    url: `/videos/${videoId}/like`,
    method: 'post'
  })
}

export const unlikeVideo = (videoId: number | string): Promise<LikeResponse> => {
  return request({
    url: `/videos/${videoId}/like`,
    method: 'delete'
  })
}

export const getVideosForReview = (params: VideoParams = {}): Promise<Video[]> => {
  return request({
    url: '/videos/review',
    method: 'get',
    params
  })
}

export const approveVideo = (
  id: number | string,
  data?: VideoReviewParams
): Promise<Video> => {
  return request({
    url: `/videos/${id}/approve`,
    method: 'post',
    data
  })
}

export const rejectVideo = (
  id: number | string,
  data?: VideoReviewParams
): Promise<Video> => {
  return request({
    url: `/videos/${id}/reject`,
    method: 'post',
    data
  })
}

export const getVideoComments = (
  videoId: number | string,
  params: { skip?: number; limit?: number } = {}
): Promise<VideoComment[]> => {
  return request({
    url: `/videos/${videoId}/comments`,
    method: 'get',
    params
  })
}

export const addVideoComment = (
  videoId: number | string,
  data: VideoCommentParams
): Promise<VideoComment> => {
  return request({
    url: `/videos/${videoId}/comments`,
    method: 'post',
    data
  })
}

export const deleteVideoComment = (commentId: number | string): Promise<void> => {
  return request({
    url: `/videos/comments/${commentId}`,
    method: 'delete'
  })
}

export const likeVideoComment = (commentId: number | string): Promise<CommentLikeResponse> => {
  return request({
    url: `/videos/comments/${commentId}/like`,
    method: 'post'
  })
}

export const dislikeVideoComment = (commentId: number | string): Promise<CommentLikeResponse> => {
  return request({
    url: `/videos/comments/${commentId}/dislike`,
    method: 'post'
  })
}
