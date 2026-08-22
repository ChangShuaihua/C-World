import { defineStore } from 'pinia'

import { getMe as apiGetMe, login as apiLogin, register as apiRegister, updateProfile as apiUpdateProfile, uploadAvatar as apiUploadAvatar, type User } from '@/api/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('cworld_token') || '',
    user: null as User | null,
  }),
  getters: {
    isAuthenticated: (state) => !!state.token,
  },
  actions: {
    async login(username: string, password: string) {
      const { data } = await apiLogin(username, password)
      this.setSession(data.token, data.user)
    },
    async register(username: string, password: string) {
      const { data } = await apiRegister(username, password)
      this.setSession(data.token, data.user)
    },
    setSession(token: string, user: User) {
      this.token = token
      this.user = user
      localStorage.setItem('cworld_token', token)
    },
    async restoreSession() {
      if (!this.token) return
      try {
        const { data } = await apiGetMe()
        this.user = data
      } catch {
        this.logout()
      }
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('cworld_token')
    },
    async updateProfile(payload: { username?: string; current_password?: string; password?: string; avatar?: string }) {
      const { data } = await apiUpdateProfile(payload)
      this.user = data
    },
    async uploadAvatar(file: File) {
      const { data } = await apiUploadAvatar(file)
      this.user = data
    },
  },
})
