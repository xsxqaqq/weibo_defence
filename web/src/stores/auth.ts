import { defineStore } from 'pinia'
import { http } from '../api/http'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    username: '' as string | null
  }),
  actions: {
    async fetchMe() {
      const { data } = await http.get('/me')
      this.username = data?.username || ''
      return this.username
    },
    async login(adminName: string, adminPwd: string) {
      const { data } = await http.post('/login', { adminName, adminPwd })
      if (data?.status === 'success') {
        this.username = data.username
        return true
      }
      return false
    },
    async logout() {
      await http.post('/logout')
      this.username = ''
    }
  }
})


