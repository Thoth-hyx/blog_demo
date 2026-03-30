<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { useThemeStore } from '@/stores/theme'
import { 
  Menu, X, Sun, Moon, Search, Home, FileText, User, Archive
} from 'lucide-vue-next'
import SearchModal from './SearchModal.vue'

const isOpen = ref(false)
const isScrolled = ref(false)
const isSearchOpen = ref(false)
const route = useRoute()
const themeStore = useThemeStore()

const navLinks = [
  { path: '/', label: '首页', icon: Home },
  { path: '/articles', label: '文章', icon: FileText },
  { path: '/archive', label: '归档', icon: Archive },
  { path: '/about', label: '关于', icon: User },
]

const handleScroll = () => {
  isScrolled.value = window.scrollY > 20
}

onMounted(() => {
  window.addEventListener('scroll', handleScroll)
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
})
</script>

<template>
  <header
    :class="[
      'fixed top-0 left-0 right-0 z-50 transition-all duration-300',
      isScrolled ? 'glass shadow-lg' : 'bg-transparent'
    ]"
  >
    <nav class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between h-16">
        <RouterLink to="/" class="flex items-center space-x-2">
          <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center hover:rotate-180 transition-transform duration-500">
            <span class="text-white font-bold text-xl">B</span>
          </div>
          <span class="text-xl font-bold gradient-text hidden sm:block">
            TBlog
          </span>
        </RouterLink>

        <div class="hidden md:flex items-center space-x-1">
          <RouterLink
            v-for="link in navLinks"
            :key="link.path"
            :to="link.path"
            :class="[
              'relative px-4 py-2 rounded-lg font-medium transition-colors flex items-center space-x-2',
              route.path === link.path
                ? 'text-primary-600 dark:text-primary-400'
                : 'text-gray-600 dark:text-gray-300 hover:text-primary-600 dark:hover:text-primary-400'
            ]"
          >
            <component :is="link.icon" :size="18" />
            <span>{{ link.label }}</span>
            <div
              v-if="route.path === link.path"
              class="absolute inset-0 bg-primary-100 dark:bg-primary-900/30 rounded-lg -z-10"
            />
          </RouterLink>
        </div>

        <div class="flex items-center space-x-2">
          <button
            @click="isSearchOpen = true"
            class="p-2 rounded-lg text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
          >
            <Search :size="20" />
          </button>

          <button
            @click="themeStore.toggleTheme"
            class="p-2 rounded-lg text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
          >
            <Sun v-if="themeStore.theme === 'dark'" :size="20" />
            <Moon v-else :size="20" />
          </button>

          <button
            @click="isOpen = !isOpen"
            class="md:hidden p-2 rounded-lg text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
          >
            <X v-if="isOpen" :size="24" />
            <Menu v-else :size="24" />
          </button>
        </div>
      </div>
    </nav>

    <div
      v-if="isOpen"
      class="md:hidden glass border-t border-gray-200/50 dark:border-gray-700/50"
    >
      <div class="px-4 py-4 space-y-2">
        <RouterLink
          v-for="(link, index) in navLinks"
          :key="link.path"
          :to="link.path"
          :class="[
            'flex items-center space-x-3 px-4 py-3 rounded-xl transition-colors',
            route.path === link.path
              ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400'
              : 'text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800'
          ]"
          :style="{ animationDelay: `${index * 0.1}s` }"
        >
          <component :is="link.icon" :size="20" />
          <span class="font-medium">{{ link.label }}</span>
        </RouterLink>
      </div>
    </div>
  </header>

  <SearchModal :is-open="isSearchOpen" @close="isSearchOpen = false" />
</template>
