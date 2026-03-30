<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { Calendar, Clock, Eye, Heart, ArrowLeft, Share2, Bookmark } from 'lucide-vue-next'
import { useBlogStore } from '@/stores/blog'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import { renderMarkdown } from '@/utils/markdown'

const route = useRoute()
const blogStore = useBlogStore()
const isLoading = ref(true)

const article = computed(() => {
  const slug = route.params.slug as string
  return blogStore.findArticleBySlug(slug)
})

const relatedArticles = computed(() => {
  if (!article.value) return []
  return blogStore.findRelatedArticles(article.value.id)
})

const formattedDate = computed(() => {
  if (!article.value) return ''
  return format(new Date(article.value.created_at), 'yyyy年MM月dd日', { locale: zhCN })
})

const renderedContent = computed(() => {
  if (!article.value) return ''
  return renderMarkdown(article.value.content)
})

onMounted(async () => {
  if (blogStore.allArticles.length === 0) {
    await blogStore.fetchArticles()
  }
  isLoading.value = false
})
</script>

<template>
  <div v-if="isLoading" class="min-h-screen pt-24 flex items-center justify-center">
    <div class="animate-spin rounded-full h-12 w-12 border-4 border-primary-500 border-t-transparent"></div>
  </div>
  
  <div v-else-if="article" class="min-h-screen pt-16">
    <article>
      <header class="relative h-[50vh] min-h-[400px] overflow-hidden">
        <img
          :src="article.cover_image || 'https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=800&h=400&fit=crop'"
          :alt="article.title"
          class="absolute inset-0 w-full h-full object-cover"
        />
        <div class="absolute inset-0 bg-gradient-to-t from-gray-900 via-gray-900/50 to-transparent" />
        
        <div class="absolute bottom-0 left-0 right-0 p-8">
          <div class="max-w-4xl mx-auto">
            <RouterLink
              to="/articles"
              class="inline-flex items-center text-gray-300 hover:text-white mb-4 transition-colors"
            >
              <ArrowLeft :size="20" class="mr-2" />
              返回文章列表
            </RouterLink>
            
            <h1 class="text-3xl sm:text-4xl lg:text-5xl font-bold text-white mb-4">
              {{ article.title }}
            </h1>
            
            <div class="flex flex-wrap items-center gap-4 text-gray-300">
              <span class="flex items-center">
                <Calendar :size="16" class="mr-2" />
                {{ formattedDate }}
              </span>
              <span class="flex items-center">
                <Clock :size="16" class="mr-2" />
                {{ article.reading_time }} 分钟阅读
              </span>
              <span class="flex items-center">
                <Eye :size="16" class="mr-2" />
                {{ article.views }} 次阅读
              </span>
            </div>
          </div>
        </div>
      </header>

      <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div class="flex items-center gap-4 mb-8">
          <img
            :src="article.author.avatar || 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=100&h=100&fit=crop'"
            :alt="article.author.name || article.author.username"
            class="w-12 h-12 rounded-full"
          />
          <div>
            <div class="font-medium text-gray-900 dark:text-white">
              {{ article.author.name || article.author.username }}
            </div>
            <div class="text-sm text-gray-500 dark:text-gray-400">
              作者
            </div>
          </div>
        </div>

        <div class="flex flex-wrap gap-2 mb-8">
          <span
            class="px-3 py-1 rounded-full text-sm font-medium"
            :style="{ backgroundColor: `${article.category.color}20`, color: article.category.color }"
          >
            {{ article.category.name }}
          </span>
          <span
            v-for="tag in article.tags"
            :key="tag.id"
            class="px-3 py-1 rounded-full text-sm bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-300"
          >
            #{{ tag.name }}
          </span>
        </div>

        <div
          class="prose prose-lg dark:prose-invert max-w-none mb-12 article-content"
          v-html="renderedContent"
        />

        <div class="flex items-center justify-between py-6 border-t border-gray-200 dark:border-gray-700">
          <div class="flex items-center space-x-4">
            <button class="flex items-center space-x-2 text-gray-600 dark:text-gray-400 hover:text-red-500 transition-colors">
              <Heart :size="20" />
              <span>{{ article.likes }}</span>
            </button>
            <button class="flex items-center space-x-2 text-gray-600 dark:text-gray-400 hover:text-primary-500 transition-colors">
              <Bookmark :size="20" />
              <span>收藏</span>
            </button>
          </div>
          <button class="flex items-center space-x-2 text-gray-600 dark:text-gray-400 hover:text-primary-500 transition-colors">
            <Share2 :size="20" />
            <span>分享</span>
          </button>
        </div>
      </div>
    </article>

    <section v-if="relatedArticles.length > 0" class="py-16 bg-gray-50 dark:bg-gray-900/50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-8">
          相关文章
        </h2>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <RouterLink
            v-for="related in relatedArticles"
            :key="related.id"
            :to="`/article/${related.slug}`"
            class="group card card-hover p-4"
          >
            <img
              :src="related.cover_image || 'https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=800&h=400&fit=crop'"
              :alt="related.title"
              class="w-full h-32 object-cover rounded-lg mb-3"
            />
            <h3 class="font-medium text-gray-900 dark:text-white group-hover:text-primary-600 dark:group-hover:text-primary-400 transition-colors line-clamp-2">
              {{ related.title }}
            </h3>
          </RouterLink>
        </div>
      </div>
    </section>
  </div>

  <div v-else class="min-h-screen pt-24 flex items-center justify-center">
    <div class="text-center">
      <h1 class="text-2xl font-bold text-gray-900 dark:text-white mb-4">
        文章未找到
      </h1>
      <RouterLink to="/articles" class="btn-primary">
        返回文章列表
      </RouterLink>
    </div>
  </div>
</template>

<style>
.article-content h1 {
  @apply text-3xl font-bold text-gray-900 dark:text-white mt-8 mb-4;
}
.article-content h2 {
  @apply text-2xl font-bold text-gray-900 dark:text-white mt-8 mb-4;
}
.article-content h3 {
  @apply text-xl font-semibold text-gray-900 dark:text-white mt-6 mb-3;
}
.article-content h4 {
  @apply text-lg font-semibold text-gray-900 dark:text-white mt-4 mb-2;
}
.article-content p {
  @apply text-gray-600 dark:text-gray-300 leading-relaxed mb-4;
}
.article-content ul {
  @apply list-disc list-inside mb-4;
}
.article-content ol {
  @apply list-decimal list-inside mb-4;
}
.article-content li {
  @apply text-gray-600 dark:text-gray-300 ml-4 mb-2;
}
.article-content a {
  @apply text-primary-500 hover:underline;
}
.article-content blockquote {
  @apply border-l-4 border-primary-500 pl-4 italic text-gray-600 dark:text-gray-400 my-4;
}
.article-content pre {
  @apply bg-gray-900 rounded-xl p-4 overflow-x-auto my-4;
}
.article-content code {
  @apply text-sm bg-gray-100 dark:bg-gray-800 px-1 py-0.5 rounded;
}
.article-content pre code {
  @apply bg-transparent p-0;
}
.article-content img {
  @apply max-w-full rounded-lg my-4;
}
.article-content table {
  @apply w-full border-collapse my-4;
}
.article-content th {
  @apply bg-gray-100 dark:bg-gray-800 px-4 py-2 text-left font-semibold;
}
.article-content td {
  @apply border border-gray-200 dark:border-gray-700 px-4 py-2;
}
.article-content hr {
  @apply my-8 border-gray-200 dark:border-gray-700;
}
</style>
