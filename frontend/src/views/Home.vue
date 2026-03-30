<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { ArrowRight, Sparkles, BookOpen, Users, TrendingUp, Code, Server, Palette, Heart, BookOpen as BookOpenIcon } from 'lucide-vue-next'
import { useBlogStore } from '@/stores/blog'
import ArticleCard from '@/components/ArticleCard.vue'

const blogStore = useBlogStore()

const featuredArticles = computed(() => blogStore.featuredArticles)
const recentArticles = computed(() => blogStore.allArticles.slice(0, 6))

const stats = computed(() => [
  { icon: BookOpen, label: '文章', value: blogStore.stats?.total_articles || 0 },
  { icon: Users, label: '访客', value: blogStore.stats?.total_visitors || 0 },
  { icon: TrendingUp, label: '浏览', value: blogStore.stats?.total_views || 0 },
])

const categoryIcons: Record<string, any> = {
  Code,
  Server,
  Palette,
  Heart,
  BookOpen: BookOpenIcon,
}
</script>

<template>
  <div class="min-h-screen">
    <section class="relative min-h-[90vh] flex items-center justify-center overflow-hidden">
      <div class="absolute inset-0 bg-gradient-to-br from-primary-500/10 via-accent-500/5 to-transparent" />
      
      <div class="absolute top-20 left-10 w-72 h-72 bg-primary-500/20 rounded-full blur-3xl animate-pulse" />
      <div class="absolute bottom-20 right-10 w-96 h-96 bg-accent-500/20 rounded-full blur-3xl animate-pulse animation-delay-400" />
      
      <div class="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        <div class="inline-flex items-center px-4 py-2 rounded-full bg-primary-100 dark:bg-primary-900/30 text-primary-700 dark:text-primary-300 text-sm font-medium mb-8">
          <Sparkles :size="16" class="mr-2" />
          欢迎来到我的博客
        </div>
        
        <h1 class="text-4xl sm:text-5xl md:text-6xl lg:text-7xl font-bold mb-6">
          <span class="text-gray-900 dark:text-white">探索</span>
          <span class="gradient-text">技术世界</span>
        </h1>
        
        <p class="text-xl text-gray-600 dark:text-gray-400 max-w-2xl mx-auto mb-10">
          分享前端开发、系统设计和产品思考的心得体会，记录成长路上的点滴收获
        </p>
        
        <div class="flex flex-col sm:flex-row items-center justify-center gap-4">
          <RouterLink to="/articles" class="btn-primary">
            浏览文章
            <ArrowRight :size="20" class="ml-2" />
          </RouterLink>
          <RouterLink to="/about" class="btn-secondary">
            了解更多
          </RouterLink>
        </div>
      </div>
    </section>

    <section class="py-16 bg-gray-50 dark:bg-gray-900/50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div
            v-for="(stat, index) in stats"
            :key="stat.label"
            class="glass-card p-6 rounded-2xl text-center hover-lift"
            :style="{ animationDelay: `${index * 0.1}s` }"
          >
            <div class="w-14 h-14 mx-auto mb-4 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center">
              <component :is="stat.icon" :size="28" class="text-white" />
            </div>
            <div class="text-3xl font-bold text-gray-900 dark:text-white mb-1">
              {{ stat.value }}
            </div>
            <div class="text-gray-600 dark:text-gray-400">
              {{ stat.label }}
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="py-20">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center mb-12">
          <h2 class="text-3xl font-bold text-gray-900 dark:text-white mb-4">
            分类浏览
          </h2>
          <p class="text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
            按照不同主题浏览文章，快速找到你感兴趣的内容
          </p>
        </div>
        
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <RouterLink
            v-for="category in blogStore.allCategories"
            :key="category.id"
            :to="`/categories?category=${category.slug}`"
            class="group p-6 rounded-2xl bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 hover:border-primary-300 dark:hover:border-primary-700 transition-all duration-300 hover:-translate-y-1 hover:shadow-xl"
          >
            <div
              class="w-12 h-12 rounded-xl flex items-center justify-center mb-4 transition-transform group-hover:scale-110"
              :style="{ backgroundColor: `${category.color}20` }"
            >
              <component
                :is="categoryIcons[category.icon] || Code"
                :size="24"
                :style="{ color: category.color }"
              />
            </div>
            <h3 class="font-semibold text-gray-900 dark:text-white mb-1">
              {{ category.name }}
            </h3>
            <p class="text-sm text-gray-600 dark:text-gray-400">
              {{ category.description }}
            </p>
          </RouterLink>
        </div>
      </div>
    </section>

    <section class="py-20 bg-gray-50 dark:bg-gray-900/50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between mb-12">
          <div>
            <h2 class="text-3xl font-bold text-gray-900 dark:text-white mb-2">
              精选文章
            </h2>
            <p class="text-gray-600 dark:text-gray-400">
              推荐阅读的高质量内容
            </p>
          </div>
          <RouterLink
            to="/articles"
            class="hidden sm:flex items-center text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300 font-medium"
          >
            查看全部
            <ArrowRight :size="20" class="ml-1" />
          </RouterLink>
        </div>
        
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <ArticleCard
            v-for="article in featuredArticles"
            :key="article.id"
            :article="article"
            featured
          />
        </div>
        
        <div class="mt-8 text-center sm:hidden">
          <RouterLink to="/articles" class="btn-primary">
            查看全部文章
            <ArrowRight :size="20" class="ml-2" />
          </RouterLink>
        </div>
      </div>
    </section>

    <section class="py-20">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between mb-12">
          <div>
            <h2 class="text-3xl font-bold text-gray-900 dark:text-white mb-2">
              最新文章
            </h2>
            <p class="text-gray-600 dark:text-gray-400">
              刚刚发布的新内容
            </p>
          </div>
          <RouterLink
            to="/articles"
            class="hidden sm:flex items-center text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300 font-medium"
          >
            查看全部
            <ArrowRight :size="20" class="ml-1" />
          </RouterLink>
        </div>
        
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <ArticleCard
            v-for="article in recentArticles"
            :key="article.id"
            :article="article"
          />
        </div>
      </div>
    </section>
  </div>
</template>
