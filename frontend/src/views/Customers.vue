<template>
  <div class="customers">
    <h2>👥 客户管理</h2>
    
    <el-card style="margin-top: 20px;">
      <el-button type="primary" @click="addDialog = true" style="margin-bottom: 15px;">
        <el-icon><Plus /></el-icon>
        添加客户
      </el-button>
      
      <el-table :data="customers" border stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="客户名称" min-width="200" />
        <el-table-column prop="industry" label="行业" width="120" />
        <el-table-column prop="scale" label="规模" width="100">
          <template #default="{ row }">
            <el-tag>{{ row.scale }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="email" label="邮箱" width="200" />
        <el-table-column prop="phone" label="电话" width="150" />
        <el-table-column prop="contact_person" label="联系人" width="120" />
        <el-table-column label="操作" width="280">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row)">详情</el-button>
            <el-button size="small" type="warning" @click="showTestNotify(row)">
              <el-icon><Bell /></el-icon>
              测试通知
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 测试通知对话框 -->
    <el-dialog v-model="testNotifyDialog" title="发送测试通知" width="500px">
      <el-form v-if="selectedCustomer" label-width="100px">
        <el-alert
          title="测试通知"
          description="将向客户发送测试通知，用于验证通知渠道是否可用"
          type="info"
          :closable="false"
          style="margin-bottom: 20px;"
        />
        
        <el-form-item label="客户名称">
          <span>{{ selectedCustomer.name }}</span>
        </el-form-item>
        
        <el-form-item label="邮箱">
          <span>{{ selectedCustomer.email || '未设置' }}</span>
        </el-form-item>
        
        <el-form-item label="电话">
          <span>{{ selectedCustomer.phone || '未设置' }}</span>
        </el-form-item>
        
        <el-form-item label="通知渠道" required>
          <el-checkbox-group v-model="selectedChannels">
            <el-checkbox label="email" :disabled="!selectedCustomer.email">
              邮箱 {{ selectedCustomer.email ? '(' + selectedCustomer.email + ')' : '' }}
            </el-checkbox>
            <el-checkbox label="sms" :disabled="!selectedCustomer.phone">
              短信 {{ selectedCustomer.phone ? '(' + selectedCustomer.phone + ')' : '' }}
            </el-checkbox>
            <el-checkbox label="wecom">企业微信</el-checkbox>
            <el-checkbox label="dingtalk">钉钉</el-checkbox>
          </el-checkbox-group>
        </el-form-item>
        
        <el-form-item label="通知内容">
          <el-input
            v-model="testNotifyContent"
            type="textarea"
            :rows="4"
            placeholder="请输入测试通知内容"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="testNotifyDialog = false">取消</el-button>
        <el-button type="primary" @click="doSendTest" :loading="sending">
          <el-icon><Send /></el-icon>
          发送测试
        </el-button>
      </template>
    </el-dialog>
    
    <!-- 添加客户对话框 -->
    <el-dialog v-model="addDialog" title="添加客户" width="500px">
      <el-form :model="newCustomer" label-width="100px">
        <el-form-item label="客户名称" required>
          <el-input v-model="newCustomer.name" placeholder="请输入客户名称" />
        </el-form-item>
        <el-form-item label="行业" required>
          <el-select v-model="newCustomer.industry" placeholder="请选择行业" style="width: 100%;">
            <el-option label="金融" value="金融" />
            <el-option label="医疗" value="医疗" />
            <el-option label="能源" value="能源" />
            <el-option label="政府" value="政府" />
            <el-option label="电信" value="电信" />
            <el-option label="互联网" value="互联网" />
            <el-option label="制造" value="制造" />
            <el-option label="零售" value="零售" />
            <el-option label="教育" value="教育" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="规模" required>
          <el-select v-model="newCustomer.scale" placeholder="请选择规模" style="width: 100%;">
            <el-option label="小型 (<1000 人)" value="small" />
            <el-option label="中型 (1000-10000 人)" value="medium" />
            <el-option label="大型 (>10000 人)" value="large" />
          </el-select>
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="newCustomer.email" placeholder="邮箱地址" />
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="newCustomer.phone" placeholder="手机号码" />
        </el-form-item>
        <el-form-item label="联系人">
          <el-input v-model="newCustomer.contact_person" placeholder="联系人姓名" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addDialog = false">取消</el-button>
        <el-button type="primary" @click="doAdd">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const customers = ref([])
const addDialog = ref(false)
const testNotifyDialog = ref(false)
const sending = ref(false)
const selectedCustomer = ref(null)
const selectedChannels = ref(['email'])
const testNotifyContent = ref('【测试通知】这是一条测试通知，用于验证通知渠道是否可用。')
const newCustomer = ref({
  name: '',
  industry: '其他',
  scale: 'medium',
  email: '',
  phone: '',
  contact_person: ''
})

const fetchCustomers = async () => {
  try {
    const res = await axios.get('/api/customers/list', { params: { page: 1, page_size: 100 } })
    customers.value = res.data.data || []
  } catch (e) {
    ElMessage.error('获取客户列表失败')
  }
}

const doAdd = async () => {
  if (!newCustomer.value.name) {
    ElMessage.warning('请输入客户名称')
    return
  }
  try {
    await axios.post('/api/customers/create', newCustomer.value)
    ElMessage.success('客户添加成功')
    addDialog.value = false
    fetchCustomers()
    newCustomer.value = { name: '', industry: '其他', scale: 'medium', email: '', phone: '', contact_person: '' }
  } catch (e) {
    ElMessage.error('添加失败')
  }
}

const viewDetail = (row) => {
  ElMessage.info('客户详情：' + row.name)
}

// 显示测试通知对话框
const showTestNotify = (row) => {
  selectedCustomer.value = row
  selectedChannels.value = ['email']
  testNotifyContent.value = '【测试通知】这是一条测试通知，用于验证通知渠道是否可用。'
  testNotifyDialog.value = true
}

// 发送测试通知
const doSendTest = async () => {
  if (!selectedCustomer.value) return
  
  if (selectedChannels.value.length === 0) {
    ElMessage.warning('请至少选择一个通知渠道')
    return
  }
  
  sending.value = true
  
  try {
    // 调用创建通知任务 API
    const response = await axios.post('/api/notifications/create', {
      subject: '测试通知 - AI 漏洞通知工具',
      content: testNotifyContent.value,
      channels: selectedChannels.value,
      customer_id: selectedCustomer.value.id
    })
    
    if (response.data.success) {
      ElMessage.success('测试通知已发送！')
      
      // 显示发送结果详情
      const results = response.data.results || []
      let detailMsg = '发送结果：\n'
      results.forEach(r => {
        const status = r.success ? '✅' : '❌'
        const channelName = {
          email: '邮箱',
          sms: '短信',
          wecom: '企业微信',
          dingtalk: '钉钉'
        }[r.channel] || r.channel
        detailMsg += `${status} ${channelName}: ${r.message}\n`
      })
      
      ElMessage({
        message: detailMsg,
        type: 'success',
        duration: 5000
      })
      
      testNotifyDialog.value = false
    } else {
      ElMessage.error('发送失败：' + (response.data.message || '未知错误'))
    }
  } catch (error) {
    console.error('发送测试通知失败:', error)
    ElMessage.error('发送失败：' + (error.response?.data?.message || '网络错误'))
  } finally {
    sending.value = false
  }
}

onMounted(() => {
  fetchCustomers()
})
</script>
