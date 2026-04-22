import type { Product } from '@/types'

export const formatPrice = (price: number | string): string => {
  return Number(price).toFixed(2)
}

export const formatDate = (date: string | Date | null | undefined, format = 'YYYY-MM-DD HH:mm:ss'): string => {
  if (!date) return ''
  const d = new Date(date)
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hours = String(d.getHours()).padStart(2, '0')
  const minutes = String(d.getMinutes()).padStart(2, '0')
  const seconds = String(d.getSeconds()).padStart(2, '0')
  
  return format
    .replace('YYYY', String(year))
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hours)
    .replace('mm', minutes)
    .replace('ss', seconds)
}

interface StatusInfo {
  text: string
  color: string
}

export const formatStatus = (status: string): StatusInfo => {
  const statusMap: Record<string, StatusInfo> = {
    'pending': { text: '待支付', color: '#ff9800' },
    'paid': { text: '已支付', color: '#4caf50' },
    'shipped': { text: '已发货', color: '#2196f3' },
    'completed': { text: '已完成', color: '#009688' },
    'cancelled': { text: '已取消', color: '#f44336' }
  }
  return statusMap[status] || { text: status, color: '#999' }
}

export const getOrderStatusText = (status: string): string => {
  const map: Record<string, string> = {
    pending: '待支付',
    paid: '已支付',
    shipped: '已发货',
    completed: '已完成',
    cancelled: '已取消'
  }
  return map[status] || status
}

type AnyFunction = (...args: unknown[]) => void

export const debounce = (fn: AnyFunction, delay = 300): AnyFunction => {
  let timer: ReturnType<typeof setTimeout> | null = null
  return function (this: unknown, ...args: unknown[]) {
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => {
      fn.apply(this, args)
    }, delay)
  }
}

export const throttle = (fn: AnyFunction, delay = 300): AnyFunction => {
  let lastTime = 0
  return function (this: unknown, ...args: unknown[]) {
    const now = Date.now()
    if (now - lastTime >= delay) {
      fn.apply(this, args)
      lastTime = now
    }
  }
}

export const copyToClipboard = async (text: string): Promise<boolean> => {
  try {
    await navigator.clipboard.writeText(text)
    return true
  } catch {
    const textarea = document.createElement('textarea')
    textarea.value = text
    textarea.style.position = 'fixed'
    textarea.style.opacity = '0'
    document.body.appendChild(textarea)
    textarea.select()
    try {
      document.execCommand('copy')
      document.body.removeChild(textarea)
      return true
    } catch {
      document.body.removeChild(textarea)
      return false
    }
  }
}

export const getImageUrl = (url: string | null | undefined): string => {
  if (!url) return ''
  if (url.startsWith('http') || url.startsWith('//')) {
    return url
  }
  if (url.startsWith('/uploads')) {
    return url
  }
  return `/uploads/${url}`
}

export const validateEmail = (email: string): boolean => {
  const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return regex.test(email)
}

export const validatePhone = (phone: string): boolean => {
  const regex = /^1[3-9]\d{9}$/
  return regex.test(phone)
}

export const getDefaultProducts = (): Product[] => [
  {
    id: 1,
    name: '舒适猫窝',
    price: 45.00,
    image_url: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=a%20cozy%20soft%20cat%20bed%20round%20shape&image_size=square',
    stock: 100,
    is_featured: 1,
    is_active: 1,
    sales_count: 0
  },
  {
    id: 2,
    name: '营养狗粮',
    price: 29.99,
    image_url: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=premium%20dog%20food%20bag%20with%20dog%20image&image_size=square',
    stock: 100,
    is_featured: 1,
    is_active: 1,
    sales_count: 0
  },
  {
    id: 3,
    name: '互动玩具',
    price: 18.50,
    image_url: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=colorful%20pet%20toys%20balls%20and%20chew%20toys&image_size=square',
    stock: 100,
    is_featured: 1,
    is_active: 1,
    sales_count: 0
  }
]
