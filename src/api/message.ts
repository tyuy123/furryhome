import request from '@/utils/request'
import type {
  Message,
  MessageConversation,
  MessageConversationDetail,
  SendMessageParams,
  MessageParams
} from '@/types'

export const getConversations = (params?: {
  skip?: number
  limit?: number
}): Promise<{
  data: MessageConversation[]
  total: number
  page: number
  page_size: number
}> => {
  return request({
    url: '/messages/conversations',
    method: 'get',
    params
  })
}

export const getUnreadCount = (): Promise<{ unread_count: number }> => {
  return request({
    url: '/messages/unread/count',
    method: 'get'
  })
}

export const getConversationDetail = (
  conversationId: number,
  params?: { skip?: number; limit?: number }
): Promise<{
  conversation: MessageConversation
  messages: Message[]
  total_messages: number
}> => {
  return request({
    url: `/messages/conversations/${conversationId}`,
    method: 'get',
    params
  })
}

export const getOrCreateConversation = (
  userId: number
): Promise<{
  conversation: MessageConversation
  messages: Message[]
  total_messages: number
  is_new: boolean
}> => {
  return request({
    url: `/messages/conversations/with/${userId}`,
    method: 'get'
  })
}

export const sendMessage = (data: SendMessageParams): Promise<Message> => {
  return request({
    url: '/messages/send',
    method: 'post',
    data
  })
}

export const replyMessage = (
  conversationId: number,
  content: string
): Promise<Message> => {
  return request({
    url: `/messages/conversations/${conversationId}/reply`,
    method: 'post',
    data: { content }
  })
}

export const markAsRead = (conversationId: number): Promise<{ marked_count: number }> => {
  return request({
    url: `/messages/conversations/${conversationId}/mark-read`,
    method: 'post'
  })
}

export const adminGetConversations = (params?: MessageParams): Promise<{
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

export const adminGetMessages = (params?: MessageParams): Promise<{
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

export const adminGetMessageDetail = (messageId: number): Promise<any> => {
  return request({
    url: `/messages/admin/messages/${messageId}`,
    method: 'get'
  })
}
