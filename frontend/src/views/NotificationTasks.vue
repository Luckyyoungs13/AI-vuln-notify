<template>
  <div class="notifications">
    <h2>📧 通知管理</h2>
    
    <el-card style="margin-top: 20px;">
      <el-button type="primary" @click="showCreateDialog" style="margin-bottom: 15px;">
        <el-icon><Plus /></el-icon>
        新建通知任务
      </el-button>
      
      <el-table :data="notifications" border stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="subject" label="主题" min-width="200" />
        <el-table-column prop="channel" label="渠道" width="120">
          <template #default="{ row }">
            <el-tag :type="getChannelType(row.channel)">{{ getChannelName(row.channel) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusName(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sent_at" label="发送时间" width="180" />
        <el-table-column prop="customer_name" label="目标客户" width="150" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row)">详情</el-button>
            <el-button size="small" type="danger" @click="cancelNotification(row)" v-if="row.status === 'pending'">取消</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next"
        @current-change="fetchNotifications"
        style="margin-top: 20px; justify-content: flex-end;"
      />
    </el-card>
    
    <!-- 创建通知任务对话框 -->
    <el-dialog v-model="createDialog" title="新建通知任务" width="600px">
      <el-form :model="newNotification" label-width="100px">
        <el-form-item label="通知主题" required>
          <el-input v-model="newNotification.subject" placeholder="请输入通知主题" />
        </el-form-item>
        <el-form-item label="通知内容" required>
          <el-input
            v-model="newNotification.content"
            type="textarea"
            :rows="6"
            placeholder="请输入通知内容"
          />
        </el-form-item>
        <el-form-item label="通知渠道" required>
          <el-checkbox-group v-model="newNotification.channels">
            <el-checkbox label="email">邮箱</el-checkbox>
            <el-checkbox label="sms">短信</el-checkbox>
            <el-checkbox label="wecom">企业微信</el-checkbox>
            <el-checkbox label="dingtalk">钉钉</el-checkbox>
          </el-checkbox-group>
        </el-form-item>
        <el-form-item label="目标客户" required>
          <el-select v-model="newNotification.customer_id" placeholder="请选择客户" style="width: 100%;">
            <el-option
              v-for="c in customers"
              :key="c.id"
              :label="c.name"
              :value="c.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="关联漏洞">
          <el-select v-model="newNotification.vulnerability_id" placeholder="可选" style="width: 100%;" clearable>
            <el-option
              v-for="v in vulnerabilities"
              :key="v.id"
              :label="v.cve_id"
              :value="v.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialog = false">取消</el-button>
        <el-button type="primary" @click="doCreate">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

const notifications = ref([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const createDialog = ref(false)
const customers = ref([])
const vulnerabilities = ref([])

const newNotification = ref({
  subject: '',
  content: '',
  channels: ['email'],
  customer_id: null,
  vulnerability_id: null
})

const fetchNotifications = async () => {
  try {
    const res = await axios.get('/api/notifications/history', {
      params: { page: page.value, page_size: pageSize.value }
    })
    notifications.value = res.data.data || []
    total.value = res.data.pagination?.total || 0
  } catch (e) {
    ElMessage.error('获取通知列表失败')
  }
}

const fetchCustomers = async () => {
  try {
    const res = await axios.get('/api/customers/list', { params: { page: 1, page_size: 100 } })
    customers.value = res.data.data || []
  } catch (e) {
    console.error('获取客户列表失败', e)
  }
}

const fetchVulnerabilities = async () => {
  try {
    const res = await axios.get('/api/vulnerabilities/list', {
      params: { page: 1, page_size: 100 }
    })
    vulnerabilities.value = res.data.data || []
  } catch (e) {
    console.error('获取漏洞列表失败', e)
  }
}

const showCreateDialog = () => {
  fetchCustomers()
  fetchVulnerabilities()
  createDialog.value = true
}

const doCreate = async () => {
  if (!newNotification.value.subject || !newNotification.value.content) {
    ElMessage.warning('请填写完整信息')
    return
  }
  if (!newNotification.value.customer_id) {
    ElMessage.warning('请选择目标客户')
    return
  }
  if (newNotification.value.channels.length === 0) {
    ElMessage.warning('请至少选择一个通知渠道')
    return
  }
  
  try {
    await axios.post('/api/notifications/create', newNotification.value)
    ElMessage.success('通知任务创建成功')
    createDialog.value = false
    fetchNotifications()
    newNotification.value = {
      subject: '',
      content: '',
      channels: ['email'],
      customer_id: null,
      vulnerability_id: null
    }
  } catch (e) {
    ElMessage.error('创建失败：' + (e.response?.data?.message || '未知错误'))
  }
}

const getChannelType = (channel) => {
  const types = {
    email: '',
    sms: 'success',
    wecom: 'warning',
    dingtalk: 'danger'
  }
  return types[channel] || ''
}

const getChannelName = (channel) => {
  const names = {
    email: '邮箱',
    sms: '短信',
    wecom: '企业微信',
    dingtalk: '钉钉'
  }
  return names[channel] || channel
}

const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    sent: 'success',
    failed: 'danger',
    cancelled: 'info'
  }
  return types[status] || ''
}

const getStatusName = (status) => {
  const names = {
    pending: '待发送',
    sent: '已发送',
    failed: '失败',
    cancelled: '已取消'
  }
  return names[status] || status
}

const viewDetail = (row) => {
  ElMessageBox.alert(
    `<div style="line-height: 2;">
      <strong>主题：</strong>${row.subject}<br>
      <strong>内容：</strong>${row.content || '无'}<br>
      <strong>渠道：</strong>${getChannelName(row.channel)}<br>
      <strong>状态：</strong>${getStatusName(row.status)}<br>
      <strong>发送时间：</strong>${row.sent_at || '未发送'}<br>
      <strong>目标客户：</strong>${row.customer_name || '无'}
    </div>`,
    '通知详情',
    { dangerouslyUseHTMLString: true }
  )
}

const cancelNotification = async (row) => {
  try {
    await ElMessageBox.confirm('确定要取消这个通知任务吗？', '确认取消', { type: 'warning' })
    await axios.post(`/api/notifications/${row.id}/cancel`)
    ElMessage.success('已取消')
    fetchNotifications()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('取消失败')
    }
  }
}

onMounted(() => {
  fetchNotifications()
})
</script>

<style scoped>
.notifications h2 {
  margin-bottom: 10px;
}
</style>
