import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import App from './App.vue'
import { useBlogStore } from './stores/blog'
import './index.css'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)

const blogStore = useBlogStore()
blogStore.initializeData()

app.mount('#app')
