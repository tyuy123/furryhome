import request from '@/utils/request'
import type {
  CheckInStatus,
  CheckInRecord,
  PointsRecord,
  PointsProduct,
  PointsOrder,
  ExchangeParams
} from '@/types'

export const getCheckInStatus = (): Promise<CheckInStatus> => {
  return request({
    url: '/points/check-in/status',
    method: 'get'
  })
}

export const checkIn = (): Promise<{
  record: CheckInRecord
  status: CheckInStatus
}> => {
  return request({
    url: '/points/check-in',
    method: 'post'
  })
}

export const getPointsRecords = (params: {
  page: number
  page_size: number
}): Promise<PointsRecord[]> => {
  return request({
    url: '/points/records',
    method: 'get',
    params
  })
}

export const getPointsProducts = (params: {
  category?: string
  page: number
  page_size: number
}): Promise<PointsProduct[]> => {
  return request({
    url: '/points/products',
    method: 'get',
    params
  })
}

export const getPointsProductDetail = (productId: number): Promise<PointsProduct> => {
  return request({
    url: `/points/products/${productId}`,
    method: 'get'
  })
}

export const exchangeProduct = (data: ExchangeParams): Promise<{
  order_id: number
  order_no: string
}> => {
  return request({
    url: '/points/exchange',
    method: 'post',
    data
  })
}

export const getMyPointsOrders = (params: {
  page: number
  page_size: number
}): Promise<PointsOrder[]> => {
  return request({
    url: '/points/orders',
    method: 'get',
    params
  })
}
