<script setup lang="ts">
import { ref, onMounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { 
  LayoutDashboard, User, LogOut, Save, Upload, 
  Menu, X, ChevronRight, Check, X as XIcon
} from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { usersApi, uploadApi } from '@/services/api'
import Cropper from 'cropperjs'
import 'cropperjs/dist/cropper.css'

const router = useRouter()
const authStore = useAuthStore()

const name = ref('')
const bio = ref('')
const avatarUrl = ref('')
const saving = ref(false)
const uploading = ref(false)
const sidebarOpen = ref(false)

const showCropper = ref(false)
const imageRef = ref<HTMLImageElement | null>(null)
const cropperInstance = ref<Cropper | null>(null)
const pendingFile = ref<File | null>(null)
const tempImageUrl = ref('')

onMounted(async () => {
  if (authStore.user) {
    name.value = authStore.user.name || ''
    bio.value = authStore.user.bio || ''
    avatarUrl.value = authStore.user.avatar || ''
  }
})

function handleAvatarSelect(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) return

  if (!file.type.startsWith('image/')) {
    alert('请选择图片文件')
    return
  }

  if (file.size > 5 * 1024 * 1024) {
    alert('图片大小不能超过 5MB')
    return
  }

  pendingFile.value = file
  const reader = new FileReader()
  reader.onload = (e) => {
    tempImageUrl.value = e.target?.result as string
    showCropper.value = true
  }
  reader.readAsDataURL(file)
  
  target.value = ''
}

watch(showCropper, async (newVal) => {
  if (newVal) {
    await nextTick()
    await nextTick()
    if (imageRef.value) {
      cropperInstance.value = new Cropper(imageRef.value, {
        aspectRatio: 1,
        viewMode: 1,
        autoCropArea: 0.9,
        responsive: true,
        guides: true,
        center: true,
        highlight: true,
        cropBoxMovable: true,
        cropBoxResizable: true,
        toggleDragModeOnDblclick: false,
      })
    }
  } else {
    if (cropperInstance.value) {
      cropperInstance.value.destroy()
      cropperInstance.value = null
    }
  }
})

function cancelCrop() {
  showCropper.value = false
  if (cropperInstance.value) {
    cropperInstance.value.destroy()
    cropperInstance.value = null
  }
  pendingFile.value = null
  tempImageUrl.value = ''
}

async function confirmCrop() {
  if (!cropperInstance.value || !pendingFile.value) return

  uploading.value = true
  
  try {
    const canvas = cropperInstance.value.getCroppedCanvas({
      width: 200,
      height: 200,
      imageSmoothingEnabled: true,
      imageSmoothingQuality: 'high'
    })

    const blob = await new Promise<Blob>((resolve, reject) => {
      canvas.toBlob((blob: Blob | null) => {
        if (blob) resolve(blob)
        else reject(new Error('Failed to create blob'))
      }, 'image/jpeg', 0.9)
    })

    const croppedFile = new File([blob], pendingFile.value.name, { type: 'image/jpeg' })
    
    const result = await uploadApi.uploadImage(croppedFile)
    avatarUrl.value = result.url
    
    showCropper.value = false
    if (cropperInstance.value) {
      cropperInstance.value.destroy()
      cropperInstance.value = null
    }
    pendingFile.value = null
    tempImageUrl.value = ''
  } catch (error) {
    console.error('Upload failed:', error)
    alert('上传失败，请重试')
  } finally {
    uploading.value = false
  }
}

async function handleSave() {
  saving.value = true
  try {
    const updateData: { name?: string; bio?: string; avatar?: string } = {}
    
    if (name.value.trim()) {
      updateData.name = name.value.trim()
    }
    if (bio.value.trim()) {
      updateData.bio = bio.value.trim()
    }
    if (avatarUrl.value) {
      updateData.avatar = avatarUrl.value
    }

    const updatedUser = await usersApi.updateMe(updateData)
    
    authStore.user = {
      ...authStore.user,
      ...updatedUser
    } as any
    localStorage.setItem('blog_user', JSON.stringify(authStore.user))
    
    window.dispatchEvent(new CustomEvent('user-updated', { detail: updatedUser }))
    
    alert('保存成功！')
  } catch (error) {
    console.error('Save failed:', error)
    alert('保存失败，请重试')
  } finally {
    saving.value = false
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
        <h1 class="text-lg font-bold">个人设置</h1>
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
          to="/admin/settings" 
          class="flex items-center gap-3 px-4 py-3 rounded-lg bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400"
        >
          <User class="w-5 h-5" />
          <span>个人设置</span>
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
            <span class="text-gray-900 dark:text-white">个人设置</span>
          </nav>
          <h1 class="text-2xl font-bold text-gray-900 dark:text-white">个人设置</h1>
        </div>

        <div class="max-w-2xl">
          <div class="bg-white dark:bg-gray-800 rounded-xl shadow-sm p-6">
            <div class="mb-6">
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">头像</label>
              <div class="flex items-center gap-4">
                <div class="w-20 h-20 rounded-full overflow-hidden bg-gray-200 dark:bg-gray-700">
                  <img 
                    v-if="avatarUrl" 
                    :src="avatarUrl" 
                    alt="Avatar" 
                    class="w-full h-full object-cover"
                  />
                  <div v-else class="w-full h-full flex items-center justify-center">
                    <User class="w-10 h-10 text-gray-400" />
                  </div>
                </div>
                <div>
                  <label class="cursor-pointer inline-flex items-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors">
                    <Upload class="w-4 h-4" />
                    <span>{{ uploading ? '处理中...' : '上传头像' }}</span>
                    <input 
                      type="file" 
                      accept="image/*" 
                      class="hidden" 
                      @change="handleAvatarSelect"
                      :disabled="uploading"
                    />
                  </label>
                  <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">支持 JPG, PNG, GIF, WebP，最大 5MB</p>
                </div>
              </div>
            </div>

            <div class="mb-6">
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">用户名</label>
              <input 
                type="text" 
                :value="authStore.user?.username" 
                disabled
                class="w-full px-4 py-2 bg-gray-100 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg text-gray-500 dark:text-gray-400 cursor-not-allowed"
              />
              <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">用户名不可修改</p>
            </div>

            <div class="mb-6">
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">昵称</label>
              <input 
                v-model="name"
                type="text" 
                placeholder="请输入昵称"
                class="w-full px-4 py-2 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:text-white"
              />
            </div>

            <div class="mb-6">
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">个人简介</label>
              <textarea 
                v-model="bio"
                rows="4"
                placeholder="介绍一下自己吧..."
                class="w-full px-4 py-2 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:text-white resize-none"
              ></textarea>
            </div>

            <div class="flex justify-end">
              <button 
                @click="handleSave"
                :disabled="saving"
                class="inline-flex items-center gap-2 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Save class="w-4 h-4" />
                <span>{{ saving ? '保存中...' : '保存修改' }}</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </main>

    <Teleport to="body">
      <div 
        v-if="showCropper" 
        class="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 p-4"
      >
        <div class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl w-full max-w-2xl">
          <div class="p-4 border-b dark:border-gray-700 flex items-center justify-between">
            <h3 class="text-lg font-semibold text-gray-900 dark:text-white">裁切头像</h3>
            <button @click="cancelCrop" class="p-1 hover:bg-gray-100 dark:hover:bg-gray-700 rounded">
              <XIcon class="w-5 h-5" />
            </button>
          </div>
          
          <div class="p-4">
            <div class="w-full h-96 bg-gray-100 dark:bg-gray-700 rounded-lg overflow-hidden">
              <img 
                ref="imageRef"
                :src="tempImageUrl"
                class="max-w-full"
                style="display: block; max-width: 100%;"
              />
            </div>
            <p class="text-sm text-gray-500 dark:text-gray-400 mt-2 text-center">
              拖动选择区域，滚轮缩放图片
            </p>
          </div>
          
          <div class="p-4 border-t dark:border-gray-700 flex justify-end gap-3">
            <button 
              @click="cancelCrop"
              class="px-4 py-2 text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
            >
              取消
            </button>
            <button 
              @click="confirmCrop"
              :disabled="uploading"
              class="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
            >
              <Check class="w-4 h-4" />
              <span>{{ uploading ? '处理中...' : '确认裁切' }}</span>
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>
