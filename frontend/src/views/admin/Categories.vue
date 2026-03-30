<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  LayoutDashboard, FolderOpen, LogOut, Menu, X, ChevronRight,
  Plus, Edit2, Trash2, Save, X as XIcon
} from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { categoriesApi } from '@/services/api'
import type { Category } from '@/services/api'

const router = useRouter()
const authStore = useAuthStore()

const categories = ref<Category[]>([])
const loading = ref(false)
const sidebarOpen = ref(false)
const showEditModal = ref(false)
const editingCategory = ref<Category | null>(null)
const editName = ref('')
const editSlug = ref('')
const editDescription = ref('')
const saving = ref(false)

onMounted(async () => {
  await fetchCategories()
})

async function fetchCategories() {
  loading.value = true
  try {
    categories.value = await categoriesApi.getAll()
  } catch (error) {
    console.error('Failed to fetch categories:', error)
  } finally {
    loading.value = false
  }
}

function openCreateModal() {
  editingCategory.value = null
  editName.value = ''
  editSlug.value = ''
  editDescription.value = ''
  showEditModal.value = true
}

function openEditModal(category: Category) {
  editingCategory.value = category
  editName.value = category.name
  editSlug.value = category.slug
  editDescription.value = category.description || ''
  showEditModal.value = true
}

async function handleSave() {
  if (!editName.value.trim()) {
    alert('请输入分类名称')
    return
  }

  saving.value = true
  try {
    const data = {
      name: editName.value.trim(),
      slug: editSlug.value.trim() || editName.value.trim().toLowerCase().replace(/\s+/g, '-'),
      description: editDescription.value.trim()
    }

    if (editingCategory.value) {
      await categoriesApi.update(editingCategory.value.id, data)
    } else {
      await categoriesApi.create(data)
    }

    showEditModal.value = false
    await fetchCategories()
  } catch (error) {
    console.error('Failed to save category:', error)
    alert('保存失败，请重试')
  } finally {
    saving.value = false
  }
}

async function handleDelete(category: Category) {
  if (!confirm(`确定要删除分类「${category.name}」吗？`)) return

  try {
    await categoriesApi.delete(category.id)
    await fetchCategories()
  } catch (error) {
    console.error('Failed to delete category:', error)
    alert('删除失败，请重试')
  }
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <div class="min-h-screen bg-gray-100 dark:bg-gray-900">
    <div class="lg:hidden fixed top-0 left-0 right-0 z-50 bg-white dark:bg-gray-800 shadow-sm">
      <div class="flex items-center justify-between p-4">
        <button @click="sidebarOpen = !sidebarOpen" class="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700">
          <Menu class="w-6 h-6" />
        </button>
        <h1 class="text-lg font-bold">分类管理</h1>
        <div class="w-10"></div>
      </div>
    </div>

    <div 
      v-if="sidebarOpen" 
      class="lg:hidden fixed inset-0 bg-black/50 z-40"
      @click="sidebarOpen = false"
    ></div>

    <aside 
      :class="[
        'fixed top-0 left-0 z-50 h-full w-64 bg-white dark:bg-gray-800 shadow-lg transform transition-transform duration-300 lg:translate-x-0',
        sidebarOpen ? 'translate-x-0' : '-translate-x-full'
      ]"
    >
      <div class="p-6 border-b dark:border-gray-700">
        <div class="flex items-center justify-between">
          <h2 class="text-xl font-bold text-gray-900 dark:text-white">管理后台</h2>
          <button @click="sidebarOpen = false" class="lg:hidden p-1 rounded hover:bg-gray-100 dark:hover:bg-gray-700">
            <X class="w-5 h-5" />
          </button>
        </div>
      </div>
      
      <nav class="p-4">
        <RouterLink 
          to="/admin" 
          class="flex items-center gap-3 px-4 py-3 rounded-lg text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
        >
          <LayoutDashboard class="w-5 h-5" />
          <span>仪表盘</span>
        </RouterLink>
        
        <RouterLink 
          to="/admin/categories" 
          class="flex items-center gap-3 px-4 py-3 rounded-lg bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400"
        >
          <FolderOpen class="w-5 h-5" />
          <span>分类管理</span>
        </RouterLink>
        
        <button 
          @click="handleLogout"
          class="w-full flex items-center gap-3 px-4 py-3 rounded-lg text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors mt-4"
        >
          <LogOut class="w-5 h-5" />
          <span>退出登录</span>
        </button>
      </nav>
    </aside>

    <main class="lg:ml-64 pt-16 lg:pt-0">
      <div class="p-6 lg:p-8">
        <div class="mb-8">
          <nav class="flex items-center gap-2 text-sm text-gray-500 dark:text-gray-400 mb-2">
            <RouterLink to="/admin" class="hover:text-blue-600 dark:hover:text-blue-400">仪表盘</RouterLink>
            <ChevronRight class="w-4 h-4" />
            <span class="text-gray-900 dark:text-white">分类管理</span>
          </nav>
          <div class="flex items-center justify-between">
            <h1 class="text-2xl font-bold text-gray-900 dark:text-white">分类管理</h1>
            <button 
              @click="openCreateModal"
              class="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              <Plus class="w-4 h-4" />
              <span>新建分类</span>
            </button>
          </div>
        </div>

        <div class="bg-white dark:bg-gray-800 rounded-xl shadow-sm overflow-hidden">
          <div v-if="loading" class="p-8 text-center text-gray-500">
            加载中...
          </div>
          
          <div v-else-if="categories.length === 0" class="p-8 text-center text-gray-500">
            暂无分类，点击上方按钮创建
          </div>
          
          <table v-else class="w-full">
            <thead class="bg-gray-50 dark:bg-gray-700/50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">名称</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">别名</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">描述</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">文章数</th>
                <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">操作</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-200 dark:divide-gray-700">
              <tr v-for="category in categories" :key="category.id" class="hover:bg-gray-50 dark:hover:bg-gray-700/50">
                <td class="px-6 py-4 whitespace-nowrap text-gray-900 dark:text-white font-medium">
                  {{ category.name }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-gray-500 dark:text-gray-400">
                  {{ category.slug }}
                </td>
                <td class="px-6 py-4 text-gray-500 dark:text-gray-400 max-w-xs truncate">
                  {{ category.description || '-' }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-gray-500 dark:text-gray-400">
                  {{ category.article_count || 0 }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-right">
                  <button 
                    @click="openEditModal(category)"
                    class="p-2 text-gray-400 hover:text-blue-600 dark:hover:text-blue-400 transition-colors"
                  >
                    <Edit2 class="w-4 h-4" />
                  </button>
                  <button 
                    @click="handleDelete(category)"
                    class="p-2 text-gray-400 hover:text-red-600 dark:hover:text-red-400 transition-colors"
                  >
                    <Trash2 class="w-4 h-4" />
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </main>

    <Teleport to="body">
      <div 
        v-if="showEditModal" 
        class="fixed inset-0 z-[100] flex items-center justify-center bg-black/50 p-4"
      >
        <div class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-md w-full">
          <div class="p-4 border-b dark:border-gray-700 flex items-center justify-between">
            <h3 class="text-lg font-semibold text-gray-900 dark:text-white">
              {{ editingCategory ? '编辑分类' : '新建分类' }}
            </h3>
            <button @click="showEditModal = false" class="p-1 hover:bg-gray-100 dark:hover:bg-gray-700 rounded">
              <XIcon class="w-5 h-5" />
            </button>
          </div>
          
          <div class="p-4 space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">名称 *</label>
              <input 
                v-model="editName"
                type="text" 
                placeholder="分类名称"
                class="w-full px-3 py-2 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:text-white"
              />
            </div>
            
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">别名</label>
              <input 
                v-model="editSlug"
                type="text" 
                placeholder="url-slug（可选，留空自动生成）"
                class="w-full px-3 py-2 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:text-white"
              />
            </div>
            
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">描述</label>
              <textarea 
                v-model="editDescription"
                rows="3"
                placeholder="分类描述（可选）"
                class="w-full px-3 py-2 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:text-white resize-none"
              ></textarea>
            </div>
          </div>
          
          <div class="p-4 border-t dark:border-gray-700 flex justify-end gap-3">
            <button 
              @click="showEditModal = false"
              class="px-4 py-2 text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
            >
              取消
            </button>
            <button 
              @click="handleSave"
              :disabled="saving"
              class="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
            >
              <Save class="w-4 h-4" />
              <span>{{ saving ? '保存中...' : '保存' }}</span>
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>
