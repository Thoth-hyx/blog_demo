<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { Plus, Edit, Trash2, Eye, Heart, Search } from 'lucide-vue-next'
import { articlesApi } from '@/services/api'
import type { Article, PaginatedResponse } from '@/services/api'

const articles = ref<Article[]>([])
const loading = ref(true)
const search = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const totalPages = ref(0)

const filterCategory = ref<string | null>(null)

async function fetchArticles() {
  loading.value = true
  try {
    const params: Record<string, unknown> = {
      page: currentPage.value,
      page_size: pageSize.value,
      include_unpublished: true
    }
    
    if (search.value) {
      params.search = search.value
    }
    if (filterCategory.value) {
      params.category = filterCategory.value
    }
    
    const response: PaginatedResponse<Article> = await articlesApi.getAll(params)
    articles.value = response.items
    total.value = response.total
    totalPages.value = response.total_pages
  } catch (error) {
    console.error('Failed to fetch articles:', error)
  } finally {
    loading.value = false
  }
}

async function handleDelete(article: Article) {
  if (!confirm(`确定要删除文章 "${article.title}" 吗？`)) {
    return
  }

  try {
    await articlesApi.delete(article.id)
    await fetchArticles()
  } catch (error) {
    console.error('Failed to delete article:', error)
    alert('删除失败，请重试')
  }
}

function handleSearch() {
  currentPage.value = 1
  fetchArticles()
}

function goToPage(page: number) {
  currentPage.value = page
  fetchArticles()
}

onMounted(fetchArticles)
</script>

<template>
  <div class="min-h-screen bg-gray-100 dark:bg-gray-900">
    <div class="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 px-6 py-4">
      <div class="max-w-7xl mx-auto flex items-center justify-between">
        <h1 class="text-xl font-semibold text-gray-900 dark:text-white">文章管理</h1>
        <RouterLink to="/admin/articles/new" class="btn-primary flex items-center space-x-2">
          <Plus :size="18" />
          <span>新建文章</span>
        </RouterLink>
      </div>
    </div>

    <div class="max-w-7xl mx-auto p-6">
      <div class="card mb-6">
        <div class="p-4 flex flex-col sm:flex-row gap-4">
          <div class="flex-1 relative">
            <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" :size="20" />
            <input
              v-model="search"
              type="text"
              placeholder="搜索文章标题、内容..."
              class="w-full pl-10 pr-4 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
              @keyup.enter="handleSearch"
            />
          </div>
          <button @click="handleSearch" class="btn-primary">
            搜索
          </button>
        </div>
      </div>

      <div v-if="loading" class="flex items-center justify-center py-20">
        <div class="animate-spin rounded-full h-12 w-12 border-4 border-primary-500 border-t-transparent"></div>
      </div>

      <div v-else class="card overflow-hidden">
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead class="bg-gray-50 dark:bg-gray-800/50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  文章
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  分类
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  统计
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  状态
                </th>
                <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  操作
                </th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-200 dark:divide-gray-700">
              <tr v-for="article in articles" :key="article.id" class="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                <td class="px-6 py-4">
                  <div class="flex items-center space-x-4">
                    <img
                      :src="article.cover_image || 'https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=200&h=200&fit=crop'"
                      :alt="article.title"
                      class="w-16 h-12 object-cover rounded-lg"
                    />
                    <div>
                      <div class="font-medium text-gray-900 dark:text-white">
                        {{ article.title }}
                      </div>
                      <div class="text-sm text-gray-500 dark:text-gray-400">
                        {{ article.created_at.split('T')[0] }}
                      </div>
                    </div>
                  </div>
                </td>
                <td class="px-6 py-4">
                  <span
                    class="px-2 py-1 rounded text-xs"
                    :style="{ backgroundColor: `${article.category.color}20`, color: article.category.color }"
                  >
                    {{ article.category.name }}
                  </span>
                </td>
                <td class="px-6 py-4">
                  <div class="flex items-center space-x-4 text-sm text-gray-500 dark:text-gray-400">
                    <span class="flex items-center">
                      <Eye :size="14" class="mr-1" />
                      {{ article.views }}
                    </span>
                    <span class="flex items-center">
                      <Heart :size="14" class="mr-1" />
                      {{ article.likes }}
                    </span>
                  </div>
                </td>
                <td class="px-6 py-4">
                  <span
                    :class="[
                      'px-2 py-1 rounded text-xs',
                      article.is_published 
                        ? 'bg-green-100 dark:bg-green-900/30 text-green-600 dark:text-green-400' 
                        : 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-600 dark:text-yellow-400'
                    ]"
                  >
                    {{ article.is_published ? '已发布' : '草稿' }}
                  </span>
                  <span
                    v-if="article.featured"
                    class="ml-2 px-2 py-1 rounded text-xs bg-purple-100 dark:bg-purple-900/30 text-purple-600 dark:text-purple-400"
                  >
                    精选
                  </span>
                </td>
                <td class="px-6 py-4 text-right">
                  <div class="flex items-center justify-end space-x-2">
                    <RouterLink
                      :to="`/article/${article.slug}`"
                      target="_blank"
                      class="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-600 dark:text-gray-400"
                      title="查看"
                    >
                      <Eye :size="18" />
                    </RouterLink>
                    <RouterLink
                      :to="`/admin/articles/${article.id}/edit`"
                      class="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-600 dark:text-gray-400"
                      title="编辑"
                    >
                      <Edit :size="18" />
                    </RouterLink>
                    <button
                      @click="handleDelete(article)"
                      class="p-2 rounded-lg hover:bg-red-100 dark:hover:bg-red-900/30 text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-400"
                      title="删除"
                    >
                      <Trash2 :size="18" />
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="articles.length === 0" class="p-12 text-center text-gray-500 dark:text-gray-400">
          暂无文章
        </div>

        <div v-if="totalPages > 1" class="px-6 py-4 border-t border-gray-200 dark:border-gray-700 flex items-center justify-between">
          <div class="text-sm text-gray-500 dark:text-gray-400">
            共 {{ total }} 篇文章
          </div>
          <div class="flex items-center space-x-2">
            <button
              v-for="page in totalPages"
              :key="page"
              @click="goToPage(page)"
              :class="[
                'px-3 py-1 rounded text-sm',
                currentPage === page
                  ? 'bg-primary-500 text-white'
                  : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-600'
              ]"
            >
              {{ page }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
