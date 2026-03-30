<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ArrowLeft, Save, Eye, Bold, Italic, Heading2, Heading3, List, Link as LinkIcon, Image as ImageIcon, Code, Upload, Palette } from 'lucide-vue-next'
import { articlesApi, categoriesApi, tagsApi, uploadApi } from '@/services/api'
import type { Category, Tag } from '@/services/api'
import { renderMarkdown } from '@/utils/markdown'

const router = useRouter()
const route = useRoute()

const isEdit = computed(() => !!route.params.id)
const articleId = computed(() => route.params.id ? Number(route.params.id) : null)

const title = ref('')
const slug = ref('')
const excerpt = ref('')
const content = ref('')
const coverImage = ref('')
const categoryId = ref<number | null>(null)
const selectedTags = ref<number[]>([])
const readingTime = ref(5)
const featured = ref(false)

const categories = ref<Category[]>([])
const tags = ref<Tag[]>([])
const loading = ref(false)
const saving = ref(false)
const preview = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const tagSearch = ref('')
const showTagDropdown = ref(false)
const showColorPicker = ref(false)

const filteredTags = computed(() => {
  if (!tagSearch.value) return tags.value
  return tags.value.filter(tag => 
    tag.name.toLowerCase().includes(tagSearch.value.toLowerCase())
  )
})

const renderedContent = computed(() => {
  return renderMarkdown(content.value)
})

function generateSlug() {
  slug.value = title.value
    .toLowerCase()
    .replace(/[^a-z0-9\u4e00-\u9fa5]+/g, '-')
    .replace(/^-|-$/g, '')
}

function insertMarkdown(before: string, after: string = '') {
  const textarea = document.querySelector('textarea[name="content"]') as HTMLTextAreaElement
  if (!textarea) return
  
  const start = textarea.selectionStart
  const end = textarea.selectionEnd
  const selectedText = content.value.substring(start, end)
  const newText = content.value.substring(0, start) + before + selectedText + after + content.value.substring(end)
  content.value = newText
  
  setTimeout(() => {
    textarea.focus()
    textarea.setSelectionRange(start + before.length, start + before.length + selectedText.length)
  }, 0)
}

function insertColor(color: string) {
  insertMarkdown(`<span style="color: ${color}">`, '</span>')
  showColorPicker.value = false
}

async function handleImageUpload(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) return
  
  try {
    const result = await uploadApi.uploadImage(file)
    insertMarkdown(`![${file.name}](${result.url})`)
  } catch (error) {
    alert('图片上传失败: ' + (error instanceof Error ? error.message : '未知错误'))
  }
  
  target.value = ''
}

async function handleCoverUpload(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) return
  
  try {
    const result = await uploadApi.uploadImage(file)
    coverImage.value = result.url
  } catch (error) {
    alert('封面图片上传失败: ' + (error instanceof Error ? error.message : '未知错误'))
  }
  
  target.value = ''
}

function toggleTag(tagId: number) {
  const index = selectedTags.value.indexOf(tagId)
  if (index > -1) {
    selectedTags.value.splice(index, 1)
  } else {
    selectedTags.value.push(tagId)
  }
}

function closeDropdowns(event: MouseEvent) {
  const target = event.target as HTMLElement
  if (!target.closest('.tag-dropdown-container')) {
    showTagDropdown.value = false
  }
  if (!target.closest('.color-picker-container')) {
    showColorPicker.value = false
  }
}

async function fetchData() {
  loading.value = true
  try {
    const [categoriesData, tagsData] = await Promise.all([
      categoriesApi.getAll(),
      tagsApi.getAll()
    ])
    categories.value = categoriesData
    tags.value = tagsData

    if (isEdit.value && articleId.value) {
      const article = await articlesApi.getById(articleId.value)
      title.value = article.title
      slug.value = article.slug
      excerpt.value = article.excerpt || ''
      content.value = article.content
      coverImage.value = article.cover_image || ''
      categoryId.value = article.category.id
      selectedTags.value = article.tags.map(t => t.id)
      readingTime.value = article.reading_time
      featured.value = article.featured
    }
  } catch (error) {
    console.error('Failed to fetch data:', error)
    errorMessage.value = '加载数据失败: ' + (error instanceof Error ? error.message : '未知错误')
  } finally {
    loading.value = false
  }
}

async function handleSave(publish: boolean = false) {
  errorMessage.value = ''
  successMessage.value = ''
  
  if (!title.value.trim()) {
    errorMessage.value = '请填写文章标题'
    return
  }
  if (!slug.value.trim()) {
    errorMessage.value = '请填写URL别名'
    return
  }
  if (!content.value.trim()) {
    errorMessage.value = '请填写文章内容'
    return
  }
  if (!categoryId.value) {
    errorMessage.value = '请选择分类'
    return
  }

  saving.value = true
  try {
    const data = {
      title: title.value.trim(),
      slug: slug.value.trim(),
      excerpt: excerpt.value.trim() || null,
      content: content.value,
      cover_image: coverImage.value.trim() || null,
      category_id: categoryId.value,
      tag_ids: selectedTags.value,
      reading_time: readingTime.value,
      featured: featured.value,
      is_published: publish
    }

    if (isEdit.value && articleId.value) {
      await articlesApi.update(articleId.value, data)
      successMessage.value = publish ? '文章已更新并发布' : '文章已保存为草稿'
    } else {
      await articlesApi.create(data)
      successMessage.value = publish ? '文章发布成功' : '草稿保存成功'
    }

    setTimeout(() => {
      router.push('/admin/articles')
    }, 1000)
  } catch (error) {
    console.error('Failed to save article:', error)
    errorMessage.value = '保存失败: ' + (error instanceof Error ? error.message : '请检查网络连接或登录状态')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  fetchData()
  document.addEventListener('click', closeDropdowns)
})

onUnmounted(() => {
  document.removeEventListener('click', closeDropdowns)
})
</script>

<template>
  <div class="min-h-screen bg-gray-100 dark:bg-gray-900">
    <div class="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 px-6 py-4">
      <div class="max-w-7xl mx-auto flex items-center justify-between">
        <div class="flex items-center space-x-4">
          <button @click="router.back()" class="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700">
            <ArrowLeft :size="20" class="text-gray-600 dark:text-gray-400" />
          </button>
          <h1 class="text-xl font-semibold text-gray-900 dark:text-white">
            {{ isEdit ? '编辑文章' : '新建文章' }}
          </h1>
        </div>
        <div class="flex items-center space-x-3">
          <button
            @click="preview = !preview"
            class="px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 flex items-center space-x-2"
          >
            <Eye :size="18" />
            <span>{{ preview ? '编辑' : '预览' }}</span>
          </button>
          <button
            @click="handleSave(false)"
            :disabled="saving"
            class="px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-50"
          >
            保存草稿
          </button>
          <button
            @click="handleSave(true)"
            :disabled="saving"
            class="btn-primary flex items-center space-x-2 disabled:opacity-50"
          >
            <Save :size="18" />
            <span>发布</span>
          </button>
        </div>
      </div>
    </div>

    <div v-if="errorMessage" class="max-w-7xl mx-auto px-6 mt-4">
      <div class="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 px-4 py-3 rounded-lg">
        {{ errorMessage }}
      </div>
    </div>

    <div v-if="successMessage" class="max-w-7xl mx-auto px-6 mt-4">
      <div class="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 text-green-700 dark:text-green-400 px-4 py-3 rounded-lg">
        {{ successMessage }}
      </div>
    </div>

    <div v-if="loading" class="flex items-center justify-center py-20">
      <div class="animate-spin rounded-full h-12 w-12 border-4 border-primary-500 border-t-transparent"></div>
    </div>

    <div v-else class="max-w-7xl mx-auto p-6">
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div class="lg:col-span-2 space-y-6">
          <div class="card p-6">
            <div class="space-y-4">
              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">文章标题 *</label>
                <input
                  v-model="title"
                  type="text"
                  placeholder="请输入文章标题"
                  class="w-full px-4 py-2.5 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                  @blur="generateSlug"
                />
              </div>

              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">URL 别名 *</label>
                <input
                  v-model="slug"
                  type="text"
                  placeholder="url-slug"
                  class="w-full px-4 py-2.5 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                />
              </div>

              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">摘要</label>
                <textarea
                  v-model="excerpt"
                  rows="3"
                  placeholder="文章摘要（可选）"
                  class="w-full px-4 py-2.5 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none resize-none"
                />
              </div>
            </div>
          </div>

          <div class="card p-6">
            <div class="flex items-center justify-between mb-4">
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">文章内容 * (支持 Markdown)</label>
              <div class="flex items-center space-x-1">
                <button @click="insertMarkdown('**', '**')" class="p-2 rounded hover:bg-gray-100 dark:hover:bg-gray-700" title="粗体">
                  <Bold :size="18" class="text-gray-600 dark:text-gray-400" />
                </button>
                <button @click="insertMarkdown('*', '*')" class="p-2 rounded hover:bg-gray-100 dark:hover:bg-gray-700" title="斜体">
                  <Italic :size="18" class="text-gray-600 dark:text-gray-400" />
                </button>
                <button @click="insertMarkdown('## ')" class="p-2 rounded hover:bg-gray-100 dark:hover:bg-gray-700" title="标题2">
                  <Heading2 :size="18" class="text-gray-600 dark:text-gray-400" />
                </button>
                <button @click="insertMarkdown('### ')" class="p-2 rounded hover:bg-gray-100 dark:hover:bg-gray-700" title="标题3">
                  <Heading3 :size="18" class="text-gray-600 dark:text-gray-400" />
                </button>
                <button @click="insertMarkdown('- ')" class="p-2 rounded hover:bg-gray-100 dark:hover:bg-gray-700" title="列表">
                  <List :size="18" class="text-gray-600 dark:text-gray-400" />
                </button>
                <button @click="insertMarkdown('[', '](url)')" class="p-2 rounded hover:bg-gray-100 dark:hover:bg-gray-700" title="链接">
                  <LinkIcon :size="18" class="text-gray-600 dark:text-gray-400" />
                </button>
                <label class="p-2 rounded hover:bg-gray-100 dark:hover:bg-gray-700 cursor-pointer" title="上传图片">
                  <ImageIcon :size="18" class="text-gray-600 dark:text-gray-400" />
                  <input type="file" accept="image/*" class="hidden" @change="handleImageUpload" />
                </label>
                <button @click="insertMarkdown('```\n', '\n```')" class="p-2 rounded hover:bg-gray-100 dark:hover:bg-gray-700" title="代码块">
                  <Code :size="18" class="text-gray-600 dark:text-gray-400" />
                </button>
                <div class="relative color-picker-container">
                  <button @click.stop="showColorPicker = !showColorPicker" class="p-2 rounded hover:bg-gray-100 dark:hover:bg-gray-700" title="字体颜色">
                    <Palette :size="18" class="text-gray-600 dark:text-gray-400" />
                  </button>
                  <div v-if="showColorPicker" class="absolute right-0 top-full mt-1 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg shadow-lg p-3 z-20">
                    <div class="grid grid-cols-6 gap-2">
                      <button
                        v-for="color in ['#000000', '#374151', '#DC2626', '#EA580C', '#CA8A04', '#16A34A', '#2563EB', '#7C3AED', '#DB2777', '#0891B2', '#65A30D', '#9333EA']"
                        :key="color"
                        @click="insertColor(color)"
                        class="w-6 h-6 rounded border border-gray-300"
                        :style="{ backgroundColor: color }"
                      />
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="!preview">
              <textarea
                v-model="content"
                name="content"
                rows="20"
                placeholder="使用 Markdown 语法编写文章内容..."
                class="w-full px-4 py-3 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none resize-none font-mono text-sm"
              />
            </div>
            <div v-else class="prose dark:prose-invert max-w-none min-h-[400px] p-4 border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-800 overflow-auto">
              <div v-html="renderedContent"></div>
            </div>
          </div>
        </div>

        <div class="space-y-6">
          <div class="card p-6">
            <h3 class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-4">文章设置</h3>
            
            <div class="space-y-4">
              <div>
                <label class="block text-sm text-gray-600 dark:text-gray-400 mb-1">封面图片</label>
                <div class="flex gap-2">
                  <input
                    v-model="coverImage"
                    type="url"
                    placeholder="图片URL"
                    class="flex-1 px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                  />
                  <label class="px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer">
                    <Upload :size="16" />
                    <input type="file" accept="image/*" class="hidden" @change="handleCoverUpload" />
                  </label>
                </div>
                <img
                  v-if="coverImage"
                  :src="coverImage"
                  alt="封面预览"
                  class="mt-2 w-full h-32 object-cover rounded-lg"
                />
              </div>

              <div>
                <label class="block text-sm text-gray-600 dark:text-gray-400 mb-1">分类 *</label>
                <select
                  v-model="categoryId"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                >
                  <option :value="null">选择分类</option>
                  <option v-for="category in categories" :key="category.id" :value="category.id">
                    {{ category.name }}
                  </option>
                </select>
              </div>

              <div class="tag-dropdown-container relative">
                <label class="block text-sm text-gray-600 dark:text-gray-400 mb-1">标签</label>
                <input
                  v-model="tagSearch"
                  type="text"
                  placeholder="搜索标签..."
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                  @focus="showTagDropdown = true"
                />
                <div
                  v-if="showTagDropdown && filteredTags.length > 0"
                  class="absolute z-10 mt-1 w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg shadow-lg max-h-48 overflow-y-auto"
                >
                  <button
                    v-for="tag in filteredTags"
                    :key="tag.id"
                    type="button"
                    @click="toggleTag(tag.id)"
                    class="w-full px-3 py-2 text-left text-sm hover:bg-gray-100 dark:hover:bg-gray-700 flex items-center justify-between"
                  >
                    <span>#{{ tag.name }}</span>
                    <span v-if="selectedTags.includes(tag.id)" class="text-primary-500">✓</span>
                  </button>
                </div>
                <div class="flex flex-wrap gap-2 mt-2">
                  <span
                    v-for="tagId in selectedTags"
                    :key="tagId"
                    class="px-2 py-1 rounded text-xs bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400"
                  >
                    #{{ tags.find(t => t.id === tagId)?.name }}
                    <button @click="toggleTag(tagId)" class="ml-1">×</button>
                  </span>
                </div>
              </div>

              <div>
                <label class="block text-sm text-gray-600 dark:text-gray-400 mb-1">预计阅读时间（分钟）</label>
                <input
                  v-model.number="readingTime"
                  type="number"
                  min="1"
                  class="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
                />
              </div>

              <div>
                <label class="flex items-center space-x-2 cursor-pointer">
                  <input
                    v-model="featured"
                    type="checkbox"
                    class="w-4 h-4 rounded border-gray-300 text-primary-500 focus:ring-primary-500"
                  />
                  <span class="text-sm text-gray-600 dark:text-gray-400">设为精选文章</span>
                </label>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
