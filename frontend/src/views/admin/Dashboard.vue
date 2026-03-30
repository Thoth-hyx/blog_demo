<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { 
  LayoutDashboard, FileText, FolderOpen, LogOut, 
  Plus, Edit, Eye, Users, Heart,
  ChevronRight, Menu, X, Settings
} from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { articlesApi, categoriesApi, statsApi } from '@/services/api'
import type { Article, Category, Stats } from '@/services/api'

const router = useRouter()
const authStore = useAuthStore()

const stats = ref<Stats | null>(null)
const recentArticles = ref<Article[]>([])
const categories = ref<Category[]>([])
const loading = ref(true)
const sidebarOpen = ref(false)

const menuItems = [
  { icon: LayoutDashboard, label: '仪表板', path: '/admin' },
  { icon: FileText, label: '文章管理', path: '/admin/articles' },
  { icon: FolderOpen, label: '分类管理', path: '/admin/categories' },
]

async function fetchData() {
  try {
    const [statsData, articlesData, categoriesData] = await Promise.all([
      statsApi.getAdmin(),
      articlesApi.getAll({ page: 1, page_size: 5, include_unpublished: true }),
      categoriesApi.getAll()
    ])
    stats.value = statsData
    recentArticles.value = articlesData.items
    categories.value = categoriesData
  } catch (error) {
    console.error('Failed to fetch data:', error)
  } finally {
    loading.value = false
  }
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}

onMounted(fetchData)
</script>

<template>
  <div class="min-h-screen bg-gray-100 dark:bg-gray-900">
    <div class="lg:hidden fixed top-0 left-0 right-0 z-40 bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 px-4 py-3 flex items-center justify-between">
      <span class="font-bold text-gray-900 dark:text-white">管理后台</span>
      <button @click="sidebarOpen = !sidebarOpen" class="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700">
        <Menu v-if="!sidebarOpen" :size="24" class="text-gray-600 dark:text-gray-400" />
        <X v-else :size="24" class="text-gray-600 dark:text-gray-400" />
      </button>
    </div>

    <div 
      v-if="sidebarOpen" 
      class="lg:hidden fixed inset-0 z-30 bg-black/50"
      @click="sidebarOpen = false"
    />

    <aside 
      :class="[
        'fixed top-0 left-0 z-30 h-full w-64 bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700 transform transition-transform duration-300 lg:translate-x-0',
        sidebarOpen ? 'translate-x-0' : '-translate-x-full'
      ]"
    >
      <div class="p-6 border-b border-gray-200 dark:border-gray-700">
        <RouterLink to="/" class="flex items-center space-x-2">
          <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center">
            <span class="text-white font-bold text-xl">B</span>
          </div>
          <span class="text-xl font-bold gradient-text">管理后台</span>
        </RouterLink>
      </div>

      <nav class="p-4 space-y-1">
        <RouterLink
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="flex items-center space-x-3 px-4 py-3 rounded-lg text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          active-class="bg-primary-50 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400"
          @click="sidebarOpen = false"
        >
          <component :is="item.icon" :size="20" />
          <span>{{ item.label }}</span>
        </RouterLink>
      </nav>

      <div class="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-200 dark:border-gray-700">
        <RouterLink 
          to="/admin/settings"
          class="flex items-center space-x-3 px-4 py-3 rounded-lg text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors mb-2"
        >
          <Settings :size="20" />
          <span>个人设置</span>
        </RouterLink>
        <div class="flex items-center space-x-3 mb-4">
          <img
            :src="authStore.user?.avatar || 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=100&h=100&fit=crop'"
            :alt="authStore.user?.name || authStore.user?.username"
            class="w-10 h-10 rounded-full"
          />
          <div class="flex-1 min-w-0">
            <div class="font-medium text-gray-900 dark:text-white truncate">
              {{ authStore.user?.name || authStore.user?.username }}
            </div>
            <div class="text-sm text-gray-500 dark:text-gray-400">管理员</div>
          </div>
        </div>
        <button
          @click="handleLogout"
          class="w-full flex items-center justify-center space-x-2 px-4 py-2 rounded-lg bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
        >
          <LogOut :size="20" />
          <span>退出登录</span>
        </button>
      </div>
    </aside>

    <main class="lg:ml-64 pt-16 lg:pt-0">
      <div class="p-6">
        <div class="flex items-center justify-between mb-8">
          <h1 class="text-2xl font-bold text-gray-900 dark:text-white">仪表板</h1>
          <RouterLink to="/admin/articles/new" class="btn-primary flex items-center space-x-2">
            <Plus :size="20" />
            <span>新建文章</span>
          </RouterLink>
        </div>

        <div v-if="loading" class="flex items-center justify-center py-12">
          <div class="animate-spin rounded-full h-12 w-12 border-4 border-primary-500 border-t-transparent"></div>
        </div>

        <template v-else>
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <div class="card p-6">
              <div class="flex items-center justify-between">
                <div>
                  <p class="text-sm text-gray-500 dark:text-gray-400">文章总数</p>
                  <p class="text-3xl font-bold text-gray-900 dark:text-white mt-1">
                    {{ stats?.total_articles || 0 }}
                  </p>
                </div>
                <div class="w-12 h-12 rounded-xl bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center">
                  <FileText :size="24" class="text-blue-600 dark:text-blue-400" />
                </div>
              </div>
            </div>

            <div class="card p-6">
              <div class="flex items-center justify-between">
                <div>
                  <p class="text-sm text-gray-500 dark:text-gray-400">总浏览量</p>
                  <p class="text-3xl font-bold text-gray-900 dark:text-white mt-1">
                    {{ stats?.total_views || 0 }}
                  </p>
                </div>
                <div class="w-12 h-12 rounded-xl bg-green-100 dark:bg-green-900/30 flex items-center justify-center">
                  <Eye :size="24" class="text-green-600 dark:text-green-400" />
                </div>
              </div>
            </div>

            <div class="card p-6">
              <div class="flex items-center justify-between">
                <div>
                  <p class="text-sm text-gray-500 dark:text-gray-400">总点赞数</p>
                  <p class="text-3xl font-bold text-gray-900 dark:text-white mt-1">
                    {{ stats?.total_likes || 0 }}
                  </p>
                </div>
                <div class="w-12 h-12 rounded-xl bg-red-100 dark:bg-red-900/30 flex items-center justify-center">
                  <Heart :size="24" class="text-red-600 dark:text-red-400" />
                </div>
              </div>
            </div>

            <div class="card p-6">
              <div class="flex items-center justify-between">
                <div>
                  <p class="text-sm text-gray-500 dark:text-gray-400">访客数</p>
                  <p class="text-3xl font-bold text-gray-900 dark:text-white mt-1">
                    {{ stats?.total_visitors || 0 }}
                  </p>
                </div>
                <div class="w-12 h-12 rounded-xl bg-purple-100 dark:bg-purple-900/30 flex items-center justify-center">
                  <Users :size="24" class="text-purple-600 dark:text-purple-400" />
                </div>
              </div>
            </div>
          </div>

          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div class="lg:col-span-2 card">
              <div class="p-6 border-b border-gray-200 dark:border-gray-700 flex items-center justify-between">
                <h2 class="text-lg font-semibold text-gray-900 dark:text-white">最近文章</h2>
                <RouterLink to="/admin/articles" class="text-primary-600 dark:text-primary-400 hover:underline text-sm flex items-center">
                  查看全部 <ChevronRight :size="16" />
                </RouterLink>
              </div>
              <div class="divide-y divide-gray-200 dark:divide-gray-700">
                <div
                  v-for="article in recentArticles"
                  :key="article.id"
                  class="p-4 flex items-center justify-between hover:bg-gray-50 dark:hover:bg-gray-800/50"
                >
                  <div class="flex-1 min-w-0">
                    <h3 class="font-medium text-gray-900 dark:text-white truncate">
                      {{ article.title }}
                    </h3>
                    <div class="flex items-center space-x-4 mt-1 text-sm text-gray-500 dark:text-gray-400">
                      <span class="flex items-center">
                        <Eye :size="14" class="mr-1" />
                        {{ article.views }}
                      </span>
                      <span class="flex items-center">
                        <Heart :size="14" class="mr-1" />
                        {{ article.likes }}
                      </span>
                      <span :class="article.is_published ? 'text-green-500' : 'text-yellow-500'">
                        {{ article.is_published ? '已发布' : '草稿' }}
                      </span>
                    </div>
                  </div>
                  <div class="flex items-center space-x-2">
                    <RouterLink
                      :to="`/admin/articles/${article.id}/edit`"
                      class="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-600 dark:text-gray-400"
                    >
                      <Edit :size="18" />
                    </RouterLink>
                  </div>
                </div>
              </div>
            </div>

            <div class="card">
              <div class="p-6 border-b border-gray-200 dark:border-gray-700">
                <h2 class="text-lg font-semibold text-gray-900 dark:text-white">分类</h2>
              </div>
              <div class="p-6">
                <div class="flex items-center justify-between mb-3">
                  <span class="text-sm font-medium text-gray-700 dark:text-gray-300">共 {{ categories.length }} 个分类</span>
                </div>
                <div class="flex flex-wrap gap-2">
                  <span
                    v-for="category in categories"
                    :key="category.id"
                    class="px-3 py-1 rounded-full text-sm"
                    :style="{ backgroundColor: `${category.color}20`, color: category.color }"
                  >
                    {{ category.name }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </template>
      </div>
    </main>
  </div>
</template>
