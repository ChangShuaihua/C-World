import { defineStore } from 'pinia'

import { login as apiLogin, register as apiRegister, type User } from '@/api/auth'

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
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('cworld_token')
    },
  },
})
