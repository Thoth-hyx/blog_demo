<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Search, Grid, List } from 'lucide-vue-next'
import { useBlogStore } from '@/stores/blog'
import ArticleCard from '@/components/ArticleCard.vue'

const route = useRoute()
const router = useRouter()
const blogStore = useBlogStore()

const searchQuery = ref('')
const selectedCategory = ref<string | null>(null)
const viewMode = ref<'grid' | 'list'>('grid')

watch(() => route.query.category, (newCategory) => {
  if (newCategory) {
    selectedCategory.value = newCategory as string
  }
}, { immediate: true })

const filteredArticles = computed(() => {
  let articles = blogStore.allArticles
  
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    articles = articles.filter(article =>
      article.title.toLowerCase().includes(query) ||
      (article.excerpt?.toLowerCase().includes(query)) ||
      article.tags.some(tag => tag.name.toLowerCase().includes(query))
    )
  }
  
  if (selectedCategory.value) {
    articles = articles.filter(article => article.category.slug === selectedCategory.value)
  }
  
  return articles
})

const categories = computed(() => blogStore.allCategories)

function selectCategory(slug: string | null) {
  selectedCategory.value = slug
  if (slug) {
    router.push({ query: { category: slug } })
  } else {
    router.push({ query: {} })
  }
}

function getCategoryCount(slug: string) {
  return blogStore.findArticlesByCategory(slug).length
}

onMounted(() => {
  blogStore.fetchCategories()
  blogStore.fetchArticles()
})
</script>

<template>
  <div class="min-h-screen pt-24 pb-16">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="text-center mb-12">
        <h1 class="text-4xl font-bold text-gray-900 dark:text-white mb-4">
          文章
        </h1>
        <p class="text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
          探索所有技术文章，按分类筛选找到你感兴趣的内容
        </p>
      </div>

      <div class="mb-8">
        <div class="flex flex-col sm:flex-row gap-4 items-center justify-between">
          <div class="relative w-full sm:w-80">
            <Search class="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              v-model="searchQuery"
              type="text"
              placeholder="搜索文章..."
              class="w-full pl-10 pr-4 py-2 rounded-xl bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 outline-none transition-all"
            />
          </div>
          
          <div class="flex items-center gap-2">
            <button
              @click="viewMode = 'grid'"
              :class="[
                'p-2 rounded-lg transition-colors',
                viewMode === 'grid' 
                  ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400'
                  : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'
              ]"
            >
              <Grid :size="20" />
            </button>
            <button
              @click="viewMode = 'list'"
              :class="[
                'p-2 rounded-lg transition-colors',
                viewMode === 'list'
                  ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400'
                  : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'
              ]"
            >
              <List :size="20" />
            </button>
          </div>
        </div>
      </div>

      <div class="mb-8">
        <div class="flex items-center gap-2 overflow-x-auto pb-2">
          <button
            @click="selectCategory(null)"
            :class="[
              'flex-shrink-0 px-4 py-2 rounded-full text-sm font-medium transition-colors',
              !selectedCategory
                ? 'bg-primary-500 text-white'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-700'
            ]"
          >
            全部
          </button>
          <button
            v-for="category in categories"
            :key="category.id"
            @click="selectCategory(category.slug)"
            :class="[
              'flex-shrink-0 px-4 py-2 rounded-full text-sm font-medium transition-colors',
              selectedCategory === category.slug
                ? 'text-white'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-700'
            ]"
            :style="selectedCategory === category.slug ? { backgroundColor: category.color } : {}"
          >
            {{ category.name }}
            <span class="ml-1 opacity-70">({{ getCategoryCount(category.slug) }})</span>
          </button>
        </div>
      </div>

      <div v-if="blogStore.isLoading" class="text-center py-20">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mx-auto"></div>
        <p class="text-gray-500 dark:text-gray-400 mt-4">加载中...</p>
      </div>
      
      <div v-else-if="filteredArticles.length > 0">
        <div 
          v-if="viewMode === 'grid'"
          class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          <ArticleCard
            v-for="article in filteredArticles"
            :key="article.id"
            :article="article"
          />
        </div>
        
        <div v-else class="space-y-4">
          <RouterLink
            v-for="article in filteredArticles"
            :key="article.id"
            :to="`/article/${article.slug}`"
            class="block bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-6 hover:border-primary-300 dark:hover:border-primary-700 transition-all duration-300 hover:shadow-lg"
          >
            <div class="flex flex-col sm:flex-row gap-4">
              <img
                v-if="article.cover_image"
                :src="article.cover_image"
                :alt="article.title"
                class="w-full sm:w-48 h-32 object-cover rounded-lg flex-shrink-0"
              />
              <div class="flex-1">
                <div class="flex items-center gap-2 mb-2">
                  <span
                    class="px-2 py-1 text-xs font-medium rounded-full"
                    :style="{ backgroundColor: `${article.category.color}20`, color: article.category.color }"
                  >
                    {{ article.category.name }}
                  </span>
                  <span class="text-xs text-gray-500 dark:text-gray-400">
                    {{ article.reading_time }} 分钟阅读
                  </span>
                </div>
                <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                  {{ article.title }}
                </h3>
                <p class="text-gray-600 dark:text-gray-400 text-sm line-clamp-2">
                  {{ article.excerpt }}
                </p>
              </div>
            </div>
          </RouterLink>
        </div>
      </div>

      <div v-else class="text-center py-20">
        <p class="text-gray-500 dark:text-gray-400 text-lg">
          没有找到匹配的文章
        </p>
      </div>
    </div>
  </div>
</template>
