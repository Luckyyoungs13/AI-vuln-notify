<template>
  <div id="app">
    <el-container>
      <el-header>
        <div class="header-content">
          <el-icon class="menu-toggle" @click="toggleSidebar" v-if="isMobile">
            <component :is="sidebarCollapsed ? 'Menu' : 'Close'" />
          </el-icon>
          <h1>🔒 AI 漏洞通知工具</h1>
          <span class="subtitle" :class="{ 'hide-on-mobile': true }">企业级安全漏洞智能通知系统</span>
        </div>
        <div class="user-info" v-if="username">
          <el-dropdown @command="handleCommand" style="margin-right: 15px;">
            <span class="user-dropdown">
              <el-icon><User /></el-icon>
              <span class="username-text">{{ username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="settings">系统设置</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button type="danger" size="small" @click="handleLogout" class="logout-btn">
            <el-icon><SwitchButton /></el-icon>
            <span class="logout-text">退出</span>
          </el-button>
        </div>
      </el-header>
      
      <el-container>
        <el-aside :width="isMobile ? (sidebarCollapsed ? '0px' : '200px') : '200px'" 
                  :class="{ 'mobile-sidebar': isMobile, 'collapsed': sidebarCollapsed }">
          <el-menu
            :default-active="activeMenu"
            router
            background-color="#304156"
            text-color="#bfcbd9"
            active-text-color="#409EFF"
            @select="handleMenuSelect"
          >
            <el-menu-item index="/">
              <el-icon><HomeFilled /></el-icon>
              <span>首页</span>
            </el-menu-item>
            <el-menu-item index="/vulnerabilities">
              <el-icon><WarningFilled /></el-icon>
              <span>漏洞管理</span>
            </el-menu-item>
            <el-menu-item index="/customers">
              <el-icon><User /></el-icon>
              <span>客户管理</span>
            </el-menu-item>
            <el-menu-item index="/notifications">
              <el-icon><Bell /></el-icon>
              <span>通知记录</span>
            </el-menu-item>
            <el-menu-item index="/notification-tasks">
              <el-icon><Message /></el-icon>
              <span>通知管理</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        
        <el-main :class="{ 'mobile-main': isMobile }">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
    
    <!-- 移动端遮罩层 -->
    <div class="sidebar-overlay" v-if="isMobile && !sidebarCollapsed" @click="sidebarCollapsed = true"></div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const activeMenu = computed(() => route.path)
const username = ref(localStorage.getItem('username') || '')
const isMobile = ref(window.innerWidth <= 768)
const sidebarCollapsed = ref(true)

// 监听窗口大小变化
const handleResize = () => {
  isMobile.value = window.innerWidth <= 768
  if (!isMobile.value) {
    sidebarCollapsed.value = false
  }
}

const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

const handleMenuSelect = () => {
  if (isMobile.value) {
    sidebarCollapsed.value = true
  }
}

// 退出登录处理
const handleLogout = () => {
  ElMessageBox.confirm(
    '确定要退出登录吗？',
    '退出确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  ).then(() => {
    // 清除本地存储
    localStorage.removeItem('access_token')
    localStorage.removeItem('username')
    
    // 显示成功提示
    ElMessage({
      type: 'success',
      message: '已退出登录',
      duration: 2000
    })
    
    // 跳转到登录页
    setTimeout(() => {
      router.push('/login')
    }, 500)
  }).catch(() => {
    // 用户取消
    ElMessage({
      type: 'info',
      message: '已取消退出',
      duration: 2000
    })
  })
}

const handleCommand = (command) => {
  if (command === 'profile') {
    ElMessage.info('个人中心开发中...')
  } else if (command === 'settings') {
    ElMessage.info('系统设置开发中...')
  }
}

// 监听存储变化和窗口大小
onMounted(() => {
  window.addEventListener('storage', () => {
    username.value = localStorage.getItem('username') || ''
  })
  window.addEventListener('resize', handleResize)
  handleResize()
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
  height: 100vh;
  overflow-x: hidden;
}

.el-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  height: 60px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 4px;
  transition: background 0.3s;
  color: white;
}

.user-dropdown:hover {
  background: rgba(255, 255, 255, 0.15);
}

.username-text {
  font-weight: 500;
}

.logout-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  
  .logout-text {
    font-weight: 500;
  }
}

/* 移动端适配 */
@media screen and (max-width: 768px) {
  .username-text {
    display: none;
  }
  
  .logout-text {
    display: none;
  }
  
  .user-info {
    gap: 10px;
  }
  
  .user-dropdown {
    padding: 6px 8px;
  }
}

.header-content {
  display: flex;
  align-items: center;
  gap: 15px;
  flex: 1;
}

.header-content h1 {
  font-size: 24px;
  font-weight: 600;
  white-space: nowrap;
}

.subtitle {
  opacity: 0.9;
  font-size: 14px;
  white-space: nowrap;
}

.menu-toggle {
  font-size: 24px;
  cursor: pointer;
  margin-right: 10px;
  transition: color 0.3s;
}

.menu-toggle:hover {
  color: rgba(255, 255, 255, 0.8);
}

.el-aside {
  background-color: #304156;
  color: #bfcbd9;
  height: calc(100vh - 60px);
  overflow-y: auto;
  overflow-x: hidden;
  transition: width 0.3s ease;
}

.el-menu {
  border-right: none;
}

.el-main {
  background-color: #f0f2f5;
  padding: 20px;
  overflow-x: hidden;
}

.el-card {
  margin-bottom: 20px;
}

/* 移动端适配 */
@media screen and (max-width: 768px) {
  .el-header {
    padding: 0 10px;
  }
  
  .header-content h1 {
    font-size: 18px;
  }
  
  .subtitle {
    display: none;
  }
  
  .user-dropdown {
    padding: 6px 8px;
  }
  
  .username-text {
    display: none;
  }
  
  .el-aside {
    position: fixed;
    left: 0;
    top: 60px;
    z-index: 1000;
    box-shadow: 2px 0 8px rgba(0, 0, 0, 0.15);
  }
  
  .el-aside.collapsed {
    width: 0 !important;
    overflow: hidden;
  }
  
  .mobile-sidebar {
    transition: width 0.3s ease;
  }
  
  .el-main {
    padding: 15px 10px;
  }
  
  .mobile-main {
    margin-left: 0 !important;
  }
  
  .sidebar-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 999;
  }
  
  .el-card {
    margin-bottom: 15px;
  }
  
  .el-table {
    font-size: 12px;
  }
  
  .el-pagination {
    justify-content: center !important;
  }
}

/* 小屏幕手机 */
@media screen and (max-width: 480px) {
  .header-content h1 {
    font-size: 16px;
  }
  
  .el-button {
    padding: 8px 12px;
    font-size: 13px;
  }
  
  .el-form-item {
    margin-bottom: 18px;
  }
}

.hide-on-mobile {
  display: inline;
}

@media screen and (max-width: 768px) {
  .hide-on-mobile {
    display: none;
  }
}
</style>
