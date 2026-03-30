<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { ArrowLeft } from 'lucide-vue-next'
import { useBlogStore } from '@/stores/blog'

const route = useRoute()
const blogStore = useBlogStore()

const tagSlug = computed(() => route.params.slug as string)

const tag = computed(() => {
  return blogStore.allTags.find(t => t.slug === tagSlug.value)
})

const articles = computed(() => {
  if (!tagSlug.value) return []
  return blogStore.findArticlesByTag(tagSlug.value)
})
</script>

<template>
  <div class="min-h-screen pt-24 pb-16">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <RouterLink
        to="/articles"
        class="inline-flex items-center text-gray-600 dark:text-gray-400 hover:text-primary-600 dark:hover:text-primary-400 mb-8 transition-colors"
      >
        <ArrowLeft :size="20" class="mr-2" />
        返回文章列表
      </RouterLink>

      <div v-if="tag" class="mb-8">
        <div class="flex items-center space-x-3 mb-4">
          <div
            class="w-12 h-12 rounded-xl flex items-center justify-center"
            :style="{ backgroundColor: `${tag.color}20` }"
          >
            <span class="text-2xl">#</span>
          </div>
          <div>
            <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
              {{ tag.name }}
            </h1>
            <p class="text-gray-500 dark:text-gray-400">
              {{ articles.length }} 篇文章
            </p>
          </div>
        </div>
      </div>

      <div v-if="articles.length > 0" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <RouterLink
          v-for="article in articles"
          :key="article.id"
          :to="`/article/${article.slug}`"
          class="group card card-hover"
        >
          <img
            :src="article.cover_image || 'https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=800&h=400&fit=crop'"
            :alt="article.title"
            class="w-full h-48 object-cover"
          />
          <div class="p-5">
            <h3 class="font-semibold text-gray-900 dark:text-white group-hover:text-primary-600 dark:group-hover:text-primary-400 transition-colors mb-2">
              {{ article.title }}
            </h3>
            <p class="text-sm text-gray-600 dark:text-gray-400 line-clamp-2">
              {{ article.excerpt }}
            </p>
          </div>
        </RouterLink>
      </div>

      <div v-else class="text-center py-20">
        <p class="text-gray-500 dark:text-gray-400 text-lg mb-4">
          没有找到相关文章
        </p>
        <RouterLink to="/articles" class="btn-primary">
          浏览全部文章
        </RouterLink>
      </div>
    </div>
  </div>
</template>
