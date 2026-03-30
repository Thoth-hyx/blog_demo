<script setup lang="ts">
import { Heart } from 'lucide-vue-next'

const currentYear = new Date().getFullYear()
</script>

<template>
  <footer class="relative bg-gray-50 dark:bg-gray-900 border-t border-gray-200 dark:border-gray-800">
    <div class="absolute inset-0 bg-gradient-to-b from-transparent to-gray-100/50 dark:to-gray-800/50 pointer-events-none" />
    
    <div class="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div class="flex flex-col sm:flex-row justify-between items-center space-y-4 sm:space-y-0">
        <p class="text-gray-600 dark:text-gray-400 text-sm">
          © {{ currentYear }} TBlog. 保留所有权利。
        </p>
        <p class="flex items-center text-gray-600 dark:text-gray-400 text-sm">
          用 <Heart :size="14" class="text-red-500 mx-1" /> 和 Vue 构建
        </p>
      </div>
    </div>
  </footer>
</template>
