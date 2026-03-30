<script setup lang="ts">
import { RouterLink } from 'vue-router'
import { Home, Search, FileQuestion } from 'lucide-vue-next'
</script>

<template>
  <div class="min-h-screen flex items-center justify-center px-4">
    <div class="text-center">
      <div class="relative inline-block mb-8">
        <div class="text-[200px] font-bold text-gray-100 dark:text-gray-800 select-none">
          404
        </div>
        <div class="absolute inset-0 flex items-center justify-center">
          <FileQuestion :size="80" class="text-primary-500" />
        </div>
      </div>

      <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-4">
        页面未找到
      </h1>
      <p class="text-gray-600 dark:text-gray-400 mb-8 max-w-md mx-auto">
        抱歉，您访问的页面不存在或已被移除。请检查URL是否正确，或返回首页继续浏览。
      </p>

      <div class="flex flex-col sm:flex-row items-center justify-center gap-4">
        <RouterLink to="/" class="btn-primary">
          <Home :size="20" class="mr-2" />
          返回首页
        </RouterLink>
        <RouterLink to="/articles" class="btn-secondary">
          <Search :size="20" class="mr-2" />
          浏览文章
        </RouterLink>
      </div>
    </div>
  </div>
</template>
