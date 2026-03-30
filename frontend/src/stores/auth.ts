import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { Author } from '@/types'
import { api } from '@/services/api'

const TOKEN_KEY = 'blog_token'
const USER_KEY = 'blog_user'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem(TOKEN_KEY))
  const user = ref<Author | null>(null)
  
  const storedUser = localStorage.getItem(USER_KEY)
  if (storedUser) {
    try {
      user.value = JSON.parse(storedUser)
    } catch {
      localStorage.removeItem(USER_KEY)
    }
  }

  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.is_admin ?? false)

  async function login(username: string, password: string): Promise<boolean> {
    try {
      const response = await api.post<{ access_token: string; user: Author }>('/auth/login', { username, password })
      token.value = response.access_token
      user.value = response.user
      localStorage.setItem(TOKEN_KEY, response.access_token)
      localStorage.setItem(USER_KEY, JSON.stringify(response.user))
      return true
    } catch (error) {
      console.error('Login failed:', error)
      return false
    }
  }

  function logout() {
    token.value = null
    user.value = null
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  }

  async function fetchCurrentUser() {
    if (!token.value) return null
    try {
      const response = await api.get<Author>('/auth/me')
      user.value = response
      localStorage.setItem(USER_KEY, JSON.stringify(response))
      return response
    } catch {
      logout()
      return null
    }
  }

  return {
    token,
    user,
    isAuthenticated,
    isAdmin,
    login,
    logout,
    fetchCurrentUser
  }
})
