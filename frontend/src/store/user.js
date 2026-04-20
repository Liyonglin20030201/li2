import { defineStore } from 'pinia'
import { login, logout, getUserInfo } from '@/api/auth'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    userInfo: null,
    isAdmin: false
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    username: (state) => state.userInfo?.username || '',
    role: (state) => state.userInfo?.role || ''
  },

  actions: {
    async login(loginData) {
      try {
        const response = await login(loginData)
        this.token = response.access_token
        this.userInfo = response.user
        this.isAdmin = response.user.role === 'admin'
        localStorage.setItem('token', this.token)
        return response
      } catch (error) {
        throw error
      }
    },

    async logout() {
      try {
        await logout()
      } catch (error) {
        console.error('Logout API error:', error)
      } finally {
        this.token = ''
        this.userInfo = null
        this.isAdmin = false
        localStorage.removeItem('token')
      }
    },

    async fetchUserInfo() {
      try {
        const response = await getUserInfo()
        this.userInfo = response.user
        this.isAdmin = response.user.role === 'admin'
        return response
      } catch (error) {
        throw error
      }
    },

    updateUserInfo(userInfo) {
      this.userInfo = userInfo
      this.isAdmin = userInfo.role === 'admin'
    }
  }
})
