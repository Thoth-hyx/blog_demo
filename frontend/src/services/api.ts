const API_BASE_URL = import.meta.env.PROD ? '/api' : '/api'

interface RequestOptions {
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  body?: Record<string, unknown>
  token?: string
}

function getStoredToken(): string | null {
  return localStorage.getItem('blog_token')
}

class ApiService {
  private baseUrl: string

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl
  }

  private async request<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
    const { method = 'GET', body, token } = options

    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    }

    const authToken = token || getStoredToken()
    if (authToken) {
      headers['Authorization'] = `Bearer ${authToken}`
    }

    const config: RequestInit = {
      method,
      headers,
    }

    if (body && method !== 'GET') {
      config.body = JSON.stringify(body)
    }

    const response = await fetch(`${this.baseUrl}${endpoint}`, config)

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'An error occurred' }))
      throw new Error(error.detail || 'An error occurred')
    }

    if (response.status === 204) {
      return {} as T
    }

    return response.json()
  }

  async get<T>(endpoint: string, token?: string): Promise<T> {
    return this.request<T>(endpoint, { method: 'GET', token })
  }

  async post<T>(endpoint: string, body: Record<string, unknown>, token?: string): Promise<T> {
    return this.request<T>(endpoint, { method: 'POST', body, token })
  }

  async put<T>(endpoint: string, body: Record<string, unknown>, token?: string): Promise<T> {
    return this.request<T>(endpoint, { method: 'PUT', body, token })
  }

  async delete<T>(endpoint: string, token?: string): Promise<T> {
    return this.request<T>(endpoint, { method: 'DELETE', token })
  }

  async uploadFile(endpoint: string, file: File): Promise<{ url: string; filename: string }> {
    const formData = new FormData()
    formData.append('file', file)

    const headers: Record<string, string> = {}
    const authToken = getStoredToken()
    if (authToken) {
      headers['Authorization'] = `Bearer ${authToken}`
    }

    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      method: 'POST',
      headers,
      body: formData,
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Upload failed' }))
      throw new Error(error.detail || 'Upload failed')
    }

    return response.json()
  }
}

export const api = new ApiService(API_BASE_URL)

export interface User {
  id: number
  username: string
  email: string
  name: string | null
  avatar: string | null
  bio: string | null
  is_admin: boolean
  created_at: string
}

export interface Category {
  id: number
  name: string
  slug: string
  description: string | null
  color: string
  icon: string
  article_count?: number
  created_at: string
}

export interface Tag {
  id: number
  name: string
  slug: string
  color: string
  article_count?: number
  created_at: string
}

export interface Article {
  id: number
  title: string
  slug: string
  excerpt: string | null
  content: string
  cover_image: string | null
  author: User
  category: Category
  tags: Tag[]
  reading_time: number
  views: number
  likes: number
  featured: boolean
  is_published: boolean
  created_at: string
  updated_at: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface Stats {
  total_articles: number
  total_views: number
  total_likes: number
  total_categories: number
  total_tags: number
  total_visitors: number
}

export interface LoginResponse {
  access_token: string
  user: User
}

export const authApi = {
  login: (username: string, password: string) =>
    api.post<LoginResponse>('/auth/login', { username, password }),
  
  register: (data: { username: string; email: string; password: string; name?: string }) =>
    api.post<User>('/auth/register', data),
  
  getMe: (token?: string) =>
    api.get<User>('/auth/me', token),
}

export const usersApi = {
  getMe: () =>
    api.get<User>('/users/me'),
  
  updateMe: (data: { name?: string; avatar?: string; bio?: string }) =>
    api.put<User>('/users/me', data),
}

export const uploadApi = {
  uploadImage: (file: File) =>
    api.uploadFile('/upload/image', file),
}

export const articlesApi = {
  getAll: (params?: { page?: number; page_size?: number; category?: string; tag?: string; search?: string; include_unpublished?: boolean }) => {
    const searchParams = new URLSearchParams()
    if (params?.page) searchParams.set('page', params.page.toString())
    if (params?.page_size) searchParams.set('page_size', params.page_size.toString())
    if (params?.category) searchParams.set('category', params.category)
    if (params?.tag) searchParams.set('tag', params.tag)
    if (params?.search) searchParams.set('search', params.search)
    if (params?.include_unpublished) searchParams.set('include_unpublished', 'true')
    
    const query = searchParams.toString()
    return api.get<PaginatedResponse<Article>>(`/articles/${query ? `?${query}` : ''}`)
  },
  
  getFeatured: (limit = 5) =>
    api.get<Article[]>(`/articles/featured?limit=${limit}`),
  
  getBySlug: (slug: string) =>
    api.get<Article>(`/articles/slug/${slug}`),
  
  getById: (id: number) =>
    api.get<Article>(`/articles/${id}`),
  
  create: (data: Record<string, unknown>) =>
    api.post<Article>('/articles/', data),
  
  update: (id: number, data: Record<string, unknown>) =>
    api.put<Article>(`/articles/${id}`, data),
  
  delete: (id: number) =>
    api.delete(`/articles/${id}`),
  
  like: (id: number) =>
    api.post<{ likes: number }>(`/articles/${id}/like`, {}),
  
  getRelated: (id: number, limit = 3) =>
    api.get<Article[]>(`/articles/${id}/related?limit=${limit}`),
}

export const categoriesApi = {
  getAll: () =>
    api.get<Category[]>('/categories/'),
  
  getBySlug: (slug: string) =>
    api.get<Category>(`/categories/slug/${slug}`),
  
  create: (data: Record<string, unknown>) =>
    api.post<Category>('/categories/', data),
  
  update: (id: number, data: Record<string, unknown>) =>
    api.put<Category>(`/categories/${id}`, data),
  
  delete: (id: number) =>
    api.delete(`/categories/${id}`),
}

export const tagsApi = {
  getAll: () =>
    api.get<Tag[]>('/tags/'),
  
  getBySlug: (slug: string) =>
    api.get<Tag>(`/tags/slug/${slug}`),
  
  create: (data: Record<string, unknown>) =>
    api.post<Tag>('/tags/', data),
  
  update: (id: number, data: Record<string, unknown>) =>
    api.put<Tag>(`/tags/${id}`, data),
  
  delete: (id: number) =>
    api.delete(`/tags/${id}`),
}

export const statsApi = {
  get: () =>
    api.get<Stats>('/stats/'),
  
  getAdmin: () =>
    api.get<Stats>('/stats/admin'),
}
