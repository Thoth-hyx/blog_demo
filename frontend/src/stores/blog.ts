import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import {
  articlesApi,
  categoriesApi,
  tagsApi,
  statsApi,
  type Article,
  type Category,
  type Tag,
  type Stats
} from '@/services/api'

export const useBlogStore = defineStore('blog', () => {
  const searchQuery = ref('')
  const isSearching = ref(false)
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  const articles = ref<Article[]>([])
  const categories = ref<Category[]>([])
  const tags = ref<Tag[]>([])
  const stats = ref<Stats | null>(null)

  const searchResults = computed(() => {
    if (!searchQuery.value.trim()) return []
    return articles.value.filter(article =>
      article.title.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
      article.excerpt?.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
      article.content.toLowerCase().includes(searchQuery.value.toLowerCase())
    )
  })

  const allArticles = computed(() => articles.value)
  const allCategories = computed(() => categories.value)
  const allTags = computed(() => tags.value)

  const featuredArticles = computed(() => articles.value.filter(a => a.featured))

  async function fetchArticles(params?: { page?: number; category?: string; tag?: string }) {
    isLoading.value = true
    error.value = null
    try {
      const response = await articlesApi.getAll({ page: params?.page || 1, page_size: 100, ...params })
      articles.value = response.items
      console.log('Fetched articles:', response.items.length, 'total:', response.total)
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to fetch articles'
      console.error('Failed to fetch articles:', e)
    } finally {
      isLoading.value = false
    }
  }

  async function fetchCategories() {
    try {
      categories.value = await categoriesApi.getAll()
      console.log('Fetched categories:', categories.value.length)
    } catch (e) {
      console.error('Failed to fetch categories:', e)
    }
  }

  async function fetchTags() {
    try {
      tags.value = await tagsApi.getAll()
    } catch (e) {
      console.error('Failed to fetch tags:', e)
    }
  }

  async function fetchStats() {
    try {
      stats.value = await statsApi.get()
    } catch (e) {
      console.error('Failed to fetch stats:', e)
    }
  }

  async function initializeData() {
    await Promise.all([
      fetchArticles(),
      fetchCategories(),
      fetchTags(),
      fetchStats()
    ])
  }

  function findArticleBySlug(slug: string): Article | undefined {
    return articles.value.find(a => a.slug === slug)
  }

  function findArticlesByCategory(categorySlug: string): Article[] {
    return articles.value.filter(a => a.category.slug === categorySlug)
  }

  function findArticlesByTag(tagSlug: string): Article[] {
    return articles.value.filter(a => a.tags.some(t => t.slug === tagSlug))
  }

  function findRelatedArticles(articleId: number, limit = 3): Article[] {
    const article = articles.value.find(a => a.id === articleId)
    if (!article) return []
    
    return articles.value
      .filter(a => a.id !== articleId && a.category.id === article.category.id)
      .slice(0, limit)
  }

  function setSearchQuery(query: string) {
    searchQuery.value = query
  }

  return {
    searchQuery,
    isSearching,
    isLoading,
    error,
    searchResults,
    articles,
    categories,
    tags,
    stats,
    allArticles,
    allCategories,
    allTags,
    featuredArticles,
    fetchArticles,
    fetchCategories,
    fetchTags,
    fetchStats,
    initializeData,
    findArticleBySlug,
    findArticlesByCategory,
    findArticlesByTag,
    findRelatedArticles,
    setSearchQuery
  }
})
