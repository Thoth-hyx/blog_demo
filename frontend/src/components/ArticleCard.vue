<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { Eye, Heart, Clock, ArrowRight } from 'lucide-vue-next'
import type { Article } from '@/types'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'

const props = defineProps<{
  article: Article
  featured?: boolean
}>()

const formattedDate = computed(() => {
  return format(new Date(props.article.created_at), 'yyyy年MM月dd日', { locale: zhCN })
})
</script>

<template>
  <RouterLink
    :to="`/article/${article.slug}`"
    class="group block card card-hover"
  >
    <div class="relative overflow-hidden">
      <img
        :src="article.cover_image || 'https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=800&h=400&fit=crop'"
        :alt="article.title"
        class="w-full h-48 object-cover transition-transform duration-500 group-hover:scale-110"
      />
      <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
      
      <div v-if="featured" class="absolute top-3 left-3">
        <span class="px-3 py-1 rounded-full text-xs font-medium bg-gradient-to-r from-primary-500 to-accent-500 text-white">
          精选
        </span>
      </div>

      <div class="absolute bottom-3 left-3 right-3 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
        <span class="inline-flex items-center text-white text-sm">
          阅读文章
          <ArrowRight :size="16" class="ml-1 group-hover:translate-x-1 transition-transform" />
        </span>
      </div>
    </div>

    <div class="p-5">
      <div class="flex items-center space-x-2 mb-3">
        <span
          class="px-2 py-1 rounded-md text-xs font-medium"
          :style="{ backgroundColor: `${article.category.color}20`, color: article.category.color }"
        >
          {{ article.category.name }}
        </span>
        <span class="text-gray-400 text-xs">•</span>
        <span class="text-gray-500 dark:text-gray-400 text-xs">{{ formattedDate }}</span>
      </div>

      <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2 line-clamp-2 group-hover:text-primary-600 dark:group-hover:text-primary-400 transition-colors">
        {{ article.title }}
      </h3>

      <p class="text-gray-600 dark:text-gray-400 text-sm mb-4 line-clamp-2">
        {{ article.excerpt }}
      </p>

      <div class="flex flex-wrap gap-2 mb-4">
        <span
          v-for="tag in article.tags.slice(0, 3)"
          :key="tag.id"
          class="px-2 py-1 rounded-md text-xs bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300"
        >
          #{{ tag.name }}
        </span>
      </div>

      <div class="flex items-center justify-between text-sm text-gray-500 dark:text-gray-400 pt-4 border-t border-gray-100 dark:border-gray-700">
        <div class="flex items-center space-x-4">
          <span class="flex items-center space-x-1">
            <Eye :size="16" />
            <span>{{ article.views }}</span>
          </span>
          <span class="flex items-center space-x-1">
            <Heart :size="16" />
            <span>{{ article.likes }}</span>
          </span>
        </div>
        <span class="flex items-center space-x-1">
          <Clock :size="16" />
          <span>{{ article.reading_time }} 分钟</span>
        </span>
      </div>
    </div>
  </RouterLink>
</template>
