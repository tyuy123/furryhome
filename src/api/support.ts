import request from '@/utils/request'
import type {
  SupportSession,
  SupportSessionDetail,
  SupportMessage
} from '@/types'

export const getSupportSessions = (params?: {
  skip?: number
  limit?: number
}): Promise<{
  data: SupportSession[]
  total: number
  page: number
  page_size: number
}> => {
  return request({
    url: '/support/sessions',
    method: 'get',
    params
  })
}

export const getSupportSessionDetail = (
  sessionId: number,
  params?: {
    skip?: number
    limit?: number
  }
): Promise<SupportSessionDetail> => {
  return request({
    url: `/support/sessions/${sessionId}`,
    method: 'get',
    params
  })
}

export const createSupportSession = (data?: {
  subject?: string
}): Promise<{
  session: SupportSession
  is_new: boolean
}> => {
  return request({
    url: '/support/sessions',
    method: 'post',
    data
  })
}

export const closeSupportSession = (sessionId: number): Promise<{
  session_id: number
  status: string
}> => {
  return request({
    url: `/support/sessions/${sessionId}/close`,
    method: 'post'
  })
}

export const getSupportUnreadCount = (): Promise<{
  unread_count: number
}> => {
  return request({
    url: '/support/unread/count',
    method: 'get'
  })
}

export const getAdminSupportSessions = (params?: {
  status?: string
  skip?: number
  limit?: number
}): Promise<{
  data: SupportSession[]
  total: number
  page: number
  page_size: number
}> => {
  return request({
    url: '/support/admin/sessions',
    method: 'get',
    params
  })
}

export const getAdminSupportSessionDetail = (
  sessionId: number,
  params?: {
    skip?: number
    limit?: number
  }
): Promise<SupportSessionDetail> => {
  return request({
    url: `/support/admin/sessions/${sessionId}`,
    method: 'get',
    params
  })
}

export const assignSupportSession = (sessionId: number): Promise<SupportSession> => {
  return request({
    url: `/support/admin/sessions/${sessionId}/assign`,
    method: 'post'
  })
}

export const closeAdminSupportSession = (sessionId: number): Promise<{
  session_id: number
  status: string
}> => {
  return request({
    url: `/support/admin/sessions/${sessionId}/close`,
    method: 'post'
  })
}

export const getAdminSupportUnreadCount = (): Promise<{
  unread_count: number
}> => {
  return request({
    url: '/support/admin/unread/count',
    method: 'get'
  })
}

class SupportWebSocket {
  private ws: WebSocket | null = null
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 3000
  private token: string | null = null
  private isAdmin: boolean = false
  
  public onMessage: ((msg: any) => void) | null = null
  public onConnected: (() => void) | null = null
  public onDisconnected: (() => void) | null = null
  public onError: ((error: Event) => void) | null = null

  constructor(isAdmin: boolean = false) {
    this.isAdmin = isAdmin
  }

  private getWsUrl(): string {
    const baseUrl = import.meta.env.VITE_API_URL || ''
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    const wsBase = baseUrl || `${protocol}//${host}`
    const path = this.isAdmin ? '/api/v1/support/admin/ws' : '/api/v1/support/ws'
    return `${wsBase}${path}?token=${this.token}`
  }

  connect(token: string): void {
    this.token = token
    this.reconnectAttempts = 0
    this.doConnect()
  }

  private doConnect(): void {
    try {
      if (this.ws) {
        this.ws.close()
      }
      
      this.ws = new WebSocket(this.getWsUrl())
      
      this.ws.onopen = () => {
        console.log('WebSocket 已连接')
        this.reconnectAttempts = 0
        if (this.onConnected) {
          this.onConnected()
        }
      }
      
      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          if (this.onMessage) {
            this.onMessage(data)
          }
        } catch (e) {
          console.error('解析 WebSocket 消息失败:', e)
        }
      }
      
      this.ws.onclose = (event) => {
        console.log('WebSocket 已断开:', event.code, event.reason)
        if (this.onDisconnected) {
          this.onDisconnected()
        }
        this.attemptReconnect()
      }
      
      this.ws.onerror = (error) => {
        console.error('WebSocket 错误:', error)
        if (this.onError) {
          this.onError(error)
        }
      }
    } catch (e) {
      console.error('创建 WebSocket 连接失败:', e)
      this.attemptReconnect()
    }
  }

  private attemptReconnect(): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      console.log(`尝试重新连接 (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`)
      setTimeout(() => {
        this.doConnect()
      }, this.reconnectDelay * this.reconnectAttempts)
    }
  }

  send(data: any): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data))
    } else {
      console.warn('WebSocket 未连接，无法发送消息')
    }
  }

  sendMessage(sessionId: number, content: string): void {
    this.send({
      type: 'message',
      session_id: sessionId,
      content: content
    })
  }

  sendTyping(sessionId: number, isTyping: boolean): void {
    this.send({
      type: 'typing',
      session_id: sessionId,
      is_typing: isTyping
    })
  }

  sendReadReceipt(sessionId: number): void {
    this.send({
      type: 'read_receipt',
      session_id: sessionId
    })
  }

  disconnect(): void {
    this.reconnectAttempts = this.maxReconnectAttempts
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN
  }
}

export const userSupportWs = new SupportWebSocket(false)
export const adminSupportWs = new SupportWebSocket(true)
