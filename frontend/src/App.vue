<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useThemeStore } from '@/stores/theme'
import { useBlogStore } from '@/stores/blog'
import Navbar from '@/components/Navbar.vue'
import Footer from '@/components/Footer.vue'
import ScrollToTop from '@/components/ScrollToTop.vue'

const route = useRoute()
const themeStore = useThemeStore()
const blogStore = useBlogStore()

const isAdminPage = computed(() => {
  return route.path.startsWith('/admin') || route.path === '/login'
})

onMounted(() => {
  themeStore.initTheme()
  blogStore.initializeData()
})
</script>

<template>
  <div class="min-h-screen bg-white dark:bg-gray-950 transition-colors duration-300">
    <Navbar v-if="!isAdminPage" />
    <main>
      <RouterView />
    </main>
    <Footer v-if="!isAdminPage" />
    <ScrollToTop v-if="!isAdminPage" />
  </div>
</template>
