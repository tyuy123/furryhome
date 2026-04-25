import request from '@/utils/request'

export const getConversations = (params?: {
  skip?: number
  limit?: number
  user_id?: number
}): Promise<{
  data: any[]
  total: number
  page: number
  page_size: number
}> => {
  return request({
    url: '/messages/admin/conversations',
    method: 'get',
    params
  })
}

export const getMessages = (params?: {
  skip?: number
  limit?: number
  conversation_id?: number
}): Promise<{
  data: any[]
  total: number
  page: number
  page_size: number
}> => {
  return request({
    url: '/messages/admin/messages',
    method: 'get',
    params
  })
}

export const getMessageDetail = (messageId: number): Promise<any> => {
  return request({
    url: `/messages/admin/messages/${messageId}`,
    method: 'get'
  })
}
