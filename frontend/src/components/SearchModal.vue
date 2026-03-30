<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { RouterLink } from 'vue-router'
import { Search, X, FileText } from 'lucide-vue-next'
import { useBlogStore } from '@/stores/blog'

const props = defineProps<{
  isOpen: boolean
}>()

const emit = defineEmits<{
  close: []
}>()

const blogStore = useBlogStore()
const searchInput = ref<HTMLInputElement | null>(null)
const query = ref('')

const results = computed(() => {
  if (!query.value.trim()) return []
  return blogStore.searchResults.slice(0, 5)
})

watch(() => props.isOpen, (newValue) => {
  if (newValue) {
    setTimeout(() => searchInput.value?.focus(), 100)
    document.body.style.overflow = 'hidden'
  } else {
    document.body.style.overflow = ''
    query.value = ''
  }
})

const handleSearch = () => {
  blogStore.setSearchQuery(query.value)
}

const handleKeydown = (e: KeyboardEvent) => {
  if (e.key === 'Escape') {
    emit('close')
  }
}
</script>

<template>
  <Teleport to="body">
    <Transition
      enter-active-class="transition-opacity duration-200"
      enter-from-class="opacity-0"
      enter-to-class="opacity-100"
      leave-active-class="transition-opacity duration-200"
      leave-from-class="opacity-100"
      leave-to-class="opacity-0"
    >
      <div
        v-if="isOpen"
        class="fixed inset-0 z-50 flex items-start justify-center pt-20 px-4"
        @keydown="handleKeydown"
      >
        <div
          class="fixed inset-0 bg-black/50 backdrop-blur-sm"
          @click="emit('close')"
        />
        
        <div class="relative w-full max-w-2xl bg-white dark:bg-gray-900 rounded-2xl shadow-2xl overflow-hidden">
          <div class="flex items-center p-4 border-b border-gray-200 dark:border-gray-700">
            <Search class="w-5 h-5 text-gray-400 mr-3" />
            <input
              ref="searchInput"
              v-model="query"
              type="text"
              placeholder="搜索文章、标签、分类..."
              class="flex-1 bg-transparent outline-none text-gray-900 dark:text-white placeholder-gray-400"
              @input="handleSearch"
            />
            <button
              @click="emit('close')"
              class="p-1 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
            >
              <X class="w-5 h-5 text-gray-400" />
            </button>
          </div>

          <div v-if="query && results.length > 0" class="max-h-96 overflow-y-auto">
            <RouterLink
              v-for="article in results"
              :key="article.id"
              :to="`/article/${article.slug}`"
              class="flex items-center p-4 hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors border-b border-gray-100 dark:border-gray-800 last:border-0"
              @click="emit('close')"
            >
              <img
                :src="article.cover_image || 'https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=800&h=400&fit=crop'"
                :alt="article.title"
                class="w-16 h-12 object-cover rounded-lg mr-4"
              />
              <div class="flex-1 min-w-0">
                <h4 class="font-medium text-gray-900 dark:text-white truncate">
                  {{ article.title }}
                </h4>
                <p class="text-sm text-gray-500 dark:text-gray-400 truncate">
                  {{ article.excerpt }}
                </p>
              </div>
              <FileText class="w-5 h-5 text-gray-400 ml-4 flex-shrink-0" />
            </RouterLink>
          </div>

          <div v-else-if="query && results.length === 0" class="p-8 text-center">
            <p class="text-gray-500 dark:text-gray-400">
              没有找到相关内容
            </p>
          </div>

          <div v-else class="p-8 text-center">
            <p class="text-gray-500 dark:text-gray-400">
              输入关键词开始搜索
            </p>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>
