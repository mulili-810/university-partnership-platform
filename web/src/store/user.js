import { defineStore } from 'pinia'
import { getMe, login as apiLogin } from '../api/auth'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: null
  }),
  getters: {
    isLoggedIn: (s) => !!s.token,
    role: (s) => s.user?.role || '',
    auditStatus: (s) => s.user?.audit_status || '',
    realName: (s) => s.user?.real_name || '',
    userId: (s) => s.user?.id
  },
  actions: {
    async login(username, password) {
      const res = await apiLogin(username, password)
      this.token = res.data.token
      this.user = res.data.user
      localStorage.setItem('token', this.token)
    },
    async fetchMe() {
      const res = await getMe()
      this.user = res.data
      return res.data
    },
    setUser(user) {
      this.user = user
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('token')
    }
  }
})
