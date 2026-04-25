import request from '@/utils/request'

export interface SettingValue {
  value: string
  description: string
}

export type SettingsMap = Record<string, SettingValue>

export const getSettings = (): Promise<SettingsMap> => {
  return request<SettingsMap>({
    url: '/settings',
    method: 'get'
  })
}

export const getSetting = (key: string): Promise<SettingValue> => {
  return request<SettingValue>({
    url: `/settings/${key}`,
    method: 'get'
  })
}

export const updateSetting = (key: string, value: string): Promise<SettingValue> => {
  return request<SettingValue>({
    url: '/settings',
    method: 'post',
    data: {
      key,
      value
    }
  })
}

export const updateSettingsBatch = (settings: Record<string, string>): Promise<SettingsMap> => {
  return request<SettingsMap>({
    url: '/settings/batch',
    method: 'post',
    data: settings
  })
}
