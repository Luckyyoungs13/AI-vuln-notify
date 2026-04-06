<template>
  <div class="dashboard">
    <h2>📊 系统概览</h2>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><User /></el-icon>
              <span>客户总数</span>
            </div>
          </template>
          <div class="card-value">{{ stats.customers || 0 }}</div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><WarningFilled /></el-icon>
              <span>漏洞总数</span>
            </div>
          </template>
          <div class="card-value">{{ stats.vulnerabilities || 0 }}</div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><Bell /></el-icon>
              <span>通知总数</span>
            </div>
          </template>
          <div class="card-value">{{ stats.notifications || 0 }}</div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><Connection /></el-icon>
              <span>关联记录</span>
            </div>
          </template>
          <div class="card-value">{{ stats.customer_vulnerabilities || 0 }}</div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>🚀 快速操作</span>
          </template>
          <el-space direction="vertical">
            <el-button type="primary" @click="$router.push('/vulnerabilities')">
              <el-icon><Search /></el-icon>
              同步漏洞数据
            </el-button>
            <el-button type="success" @click="$router.push('/customers')">
              <el-icon><Plus /></el-icon>
              添加新客户
            </el-button>
            <el-button type="warning" @click="$router.push('/notifications')">
              <el-icon><Bell /></el-icon>
              发送通知
            </el-button>
          </el-space>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>ℹ️ 系统信息</span>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="系统名称">AI 漏洞通知工具</el-descriptions-item>
            <el-descriptions-item label="版本">v1.0.0</el-descriptions-item>
            <el-descriptions-item label="API 地址">http://www.kdsec.cloud:8000</el-descriptions-item>
            <el-descriptions-item label="前端地址">http://www.kdsec.cloud:5173</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import axios from 'axios'

const stats = ref({})
const refreshTimer = ref(null)

const fetchStats = async () => {
  try {
    const res = await axios.get('/api/stats')
    stats.value = res.data.data || {}
  } catch (e) {
    console.error('获取统计失败', e)
  }
}

// 启动自动刷新（每 10 秒）
const startAutoRefresh = () => {
  refreshTimer.value = setInterval(() => {
    fetchStats()
  }, 10000)
}

// 停止自动刷新
const stopAutoRefresh = () => {
  if (refreshTimer.value) {
    clearInterval(refreshTimer.value)
    refreshTimer.value = null
  }
}

onMounted(() => {
  fetchStats()  // 首次立即获取
  startAutoRefresh()  // 启动自动刷新
})

onUnmounted(() => {
  stopAutoRefresh()  // 组件销毁时停止刷新
})
</script>

<style scoped>
.dashboard h2 {
  margin-bottom: 10px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
}

.card-value {
  font-size: 36px;
  font-weight: bold;
  color: #409EFF;
  text-align: center;
  padding: 20px 0;
}

/* 移动端适配 */
@media screen and (max-width: 768px) {
  .dashboard h2 {
    font-size: 20px;
  }
  
  .card-value {
    font-size: 28px;
    padding: 15px 0;
  }
  
  :deep(.el-col) {
    margin-bottom: 15px;
  }
  
  :deep(.el-card__header) {
    padding: 12px 15px;
  }
  
  :deep(.el-card__body) {
    padding: 15px;
  }
}

@media screen and (max-width: 480px) {
  .card-value {
    font-size: 24px;
  }
}
</style>
