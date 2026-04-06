<template>
  <div class="notifications">
    <h2>🔔 通知记录</h2>
    
    <el-card style="margin-top: 20px;">
      <el-table :data="notifications" border stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="customer_id" label="客户 ID" width="100" />
        <el-table-column prop="channel" label="渠道" width="100">
          <template #default="{ row }">
            <el-tag :type="getChannelType(row.channel)">{{ getChannelName(row.channel) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="subject" label="主题" min-width="250" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'sent' ? 'success' : row.status === 'failed' ? 'danger' : 'warning'">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sent_at" label="发送时间" width="180" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const notifications = ref([])

const fetchNotifications = async () => {
  try {
    const res = await axios.get('/api/notifications/history', { params: { limit: 50 } })
    notifications.value = res.data.data || []
  } catch (e) {
    ElMessage.error('获取通知历史失败')
  }
}

const getChannelType = (channel) => {
  const types = { email: 'primary', sms: 'warning', in_app: 'success', webhook: 'info' }
  return types[channel] || ''
}

const getChannelName = (channel) => {
  const names = { email: '邮件', sms: '短信', in_app: '应用内', webhook: 'Webhook' }
  return names[channel] || channel
}

onMounted(() => {
  fetchNotifications()
})
</script>
