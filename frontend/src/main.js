import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import App from './App.vue'
import router from './router'
import axios from 'axios'

const app = createApp(App)
const pinia = createPinia()

// 注册所有图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 配置 axios - 直接访问后端 API（不通过代理）
axios.defaults.baseURL = 'http://49.51.245.237:8000'

// 请求拦截器 - 自动添加认证头和 Content-Type
axios.interceptors.request.use(
  config => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    // 确保登录请求使用正确的 Content-Type
    if (config.url && config.url.includes('/auth/login')) {
      config.headers['Content-Type'] = 'application/x-www-form-urlencoded'
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器 - 处理 401 错误和网络错误
axios.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('username')
      ElMessage.error('登录已过期，请重新登录')
      window.location.href = '/login'
    } else if (error.code === 'ERR_NETWORK' || !error.response) {
      ElMessage.error('无法连接到服务器，请检查网络')
    }
    return Promise.reject(error)
  }
)

app.use(pinia)
app.use(router)
app.use(ElementPlus)

app.mount('#app')
