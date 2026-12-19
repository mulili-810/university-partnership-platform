import axios from 'axios'
import { useUserStore } from '../store/user'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 10000
})

request.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

request.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res && res.code !== 0) {
      return Promise.reject(new Error(res.msg || '请求失败'))
    }
    return res
  },
  (error) => {
    const msg = error.response?.data?.msg || error.message || '请求失败'
    if (error.response?.status === 401 || (error.response?.status === 403 && msg.includes('禁用'))) {
      useUserStore().logout()
      window.location.assign('/login')
    } else if (error.response?.status === 403 && msg.includes('审核')) {
      useUserStore().fetchMe().then(() => window.location.assign('/audit-status')).catch(() => {})
    }
    return Promise.reject(new Error(msg))
  }
)

export default request
