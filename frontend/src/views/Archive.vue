<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { Calendar, ArrowRight } from 'lucide-vue-next'
import { useBlogStore } from '@/stores/blog'

const blogStore = useBlogStore()

const archiveData = computed(() => {
  const articles = blogStore.allArticles
  const archive: Record<string, { year: number; month: number; articles: typeof articles }> = {}

  articles.forEach(article => {
    const date = new Date(article.created_at)
    const year = date.getFullYear()
    const month = date.getMonth() + 1
    const key = `${year}-${month}`

    if (!archive[key]) {
      archive[key] = { year, month, articles: [] }
    }
    archive[key].articles.push(article)
  })

  return Object.values(archive).sort((a, b) => {
    if (a.year !== b.year) return b.year - a.year
    return b.month - a.month
  })
})
</script>

<template>
  <div class="min-h-screen pt-24 pb-16">
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="text-center mb-12">
        <h1 class="text-4xl font-bold text-gray-900 dark:text-white mb-4">
          文章归档
        </h1>
        <p class="text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
          按时间顺序浏览所有文章
        </p>
      </div>

      <div class="space-y-8">
        <div
          v-for="group in archiveData"
          :key="`${group.year}-${group.month}`"
          class="relative"
        >
          <div class="sticky top-20 z-10 bg-gray-50 dark:bg-gray-900 py-2">
            <div class="flex items-center space-x-3">
              <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center">
                <Calendar :size="20" class="text-white" />
              </div>
              <div>
                <h2 class="text-lg font-semibold text-gray-900 dark:text-white">
                  {{ group.year }}年{{ group.month }}月
                </h2>
                <p class="text-sm text-gray-500 dark:text-gray-400">
                  {{ group.articles.length }} 篇文章
                </p>
              </div>
            </div>
          </div>

          <div class="mt-4 space-y-3 ml-13 pl-4 border-l-2 border-gray-200 dark:border-gray-700">
            <RouterLink
              v-for="article in group.articles"
              :key="article.id"
              :to="`/article/${article.slug}`"
              class="group flex items-start justify-between p-4 rounded-xl bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 hover:border-primary-300 dark:hover:border-primary-700 transition-all duration-300"
            >
              <div class="flex-1 min-w-0">
                <h3 class="font-medium text-gray-900 dark:text-white group-hover:text-primary-600 dark:group-hover:text-primary-400 transition-colors truncate">
                  {{ article.title }}
                </h3>
                <p class="text-sm text-gray-500 dark:text-gray-400 mt-1 line-clamp-1">
                  {{ article.excerpt }}
                </p>
              </div>
              <ArrowRight :size="20" class="ml-4 text-gray-400 group-hover:text-primary-500 transition-colors flex-shrink-0" />
            </RouterLink>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
