<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { Github, Mail, Coffee } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import type { User } from '@/services/api'

const authStore = useAuthStore()

const author = ref<User | null>(null)

const socialLinks = [
  { icon: Github, href: 'https://github.com', label: 'GitHub', color: '#333' },
  { icon: Mail, href: 'mailto:contact@tblog.com', label: 'Email', color: '#EA4335' },
]

function handleUserUpdate(event: CustomEvent<User>) {
  author.value = event.detail
}

onMounted(() => {
  if (authStore.user) {
    author.value = authStore.user
  }
  window.addEventListener('user-updated', handleUserUpdate as EventListener)
})

onUnmounted(() => {
  window.removeEventListener('user-updated', handleUserUpdate as EventListener)
})
</script>

<template>
  <div class="min-h-screen pt-24 pb-16">
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="text-center mb-12">
        <div class="relative inline-block mb-6">
          <img
            :src="author?.avatar || 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=200&h=200&fit=crop'"
            :alt="author?.name || author?.username || 'User'"
            class="w-32 h-32 rounded-full ring-4 ring-white dark:ring-gray-800 shadow-xl object-cover"
          />
          <div class="absolute -bottom-2 -right-2 w-10 h-10 rounded-full bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center">
            <Coffee :size="20" class="text-white" />
          </div>
        </div>

        <h1 class="text-4xl font-bold text-gray-900 dark:text-white mb-2">
          {{ author?.name || author?.username || 'TBlog' }}
        </h1>

        <div class="flex justify-center space-x-3 mt-6">
          <a
            v-for="social in socialLinks"
            :key="social.label"
            :href="social.href"
            target="_blank"
            rel="noopener noreferrer"
            class="p-3 rounded-xl bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:text-white transition-all duration-300"
            :style="{ '--hover-bg': social.color }"
            :aria-label="social.label"
          >
            <component :is="social.icon" :size="20" />
          </a>
        </div>
      </div>

      <div class="card p-8">
        <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-4">
          关于我
        </h2>
        <p class="text-gray-600 dark:text-gray-400 leading-relaxed whitespace-pre-wrap">
          {{ author?.bio || '暂无个人简介' }}
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
a:hover {
  background-color: var(--hover-bg);
}
</style>
