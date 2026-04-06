<template>
  <div class="vulnerabilities">
    <h2>🔒 漏洞管理</h2>
    
    <el-card style="margin-top: 20px;">
      <el-form :inline="true">
        <el-form-item label="关键词">
          <el-input v-model="keyword" placeholder="CVE 编号或关键词" style="width: 200px;" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchVulns">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
        </el-form-item>
        <el-form-item>
          <el-button type="success" @click="syncDialog = true">
            <el-icon><Download /></el-icon>
            同步漏洞
          </el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="vulns" border stripe style="width: 100%">
        <el-table-column prop="cve_id" label="CVE 编号" width="180" />
        <el-table-column prop="title" label="标题" min-width="300" />
        <el-table-column prop="cvss_score" label="CVSS" width="80">
          <template #default="{ row }">
            <el-tag :type="getSeverityType(row.cvss_score)">{{ row.cvss_score }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="severity" label="严重性" width="100">
          <template #default="{ row }">
            <el-tag :type="getSeverityType(row.cvss_score)" effect="dark">{{ row.severity }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="published_date" label="发布日期" width="120" />
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row)">详情</el-button>
            <el-button size="small" type="primary" @click="assignVuln(row)">分配</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next"
        @current-change="fetchVulns"
        style="margin-top: 20px; justify-content: flex-end;"
      />
    </el-card>
    
    <!-- 同步对话框 -->
    <el-dialog v-model="syncDialog" title="同步漏洞数据" width="400px">
      <el-form>
        <el-form-item label="CVE 编号">
          <el-input v-model="syncCveIds" placeholder="CVE-2024-1234,CVE-2024-5678" />
        </el-form-item>
        <el-form-item label="搜索关键词">
          <el-input v-model="syncKeyword" placeholder="如：log4j, spring" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="syncDialog = false">取消</el-button>
        <el-button type="primary" @click="doSync">同步</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const vulns = ref([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const keyword = ref('')
const syncDialog = ref(false)
const syncCveIds = ref('')
const syncKeyword = ref('')

const fetchVulns = async () => {
  try {
    const res = await axios.get('/api/vulnerabilities/list', {
      params: { page: page.value, page_size: pageSize.value, keyword: keyword.value }
    })
    vulns.value = res.data.data || []
    total.value = res.data.pagination?.total || 0
  } catch (e) {
    ElMessage.error('获取漏洞列表失败')
  }
}

const searchVulns = () => {
  page.value = 1
  fetchVulns()
}

const doSync = async () => {
  try {
    const cve_ids = syncCveIds.value ? syncCveIds.value.split(',').map(s => s.trim()) : null
    await axios.post('/api/vulnerabilities/sync', { cve_ids, keyword: syncKeyword.value })
    ElMessage.success('同步完成')
    syncDialog.value = false
    fetchVulns()
  } catch (e) {
    ElMessage.error('同步失败')
  }
}

const getSeverityType = (score) => {
  if (score >= 9) return 'danger'
  if (score >= 7) return 'warning'
  if (score >= 4) return 'primary'
  return 'success'
}

const viewDetail = (row) => {
  ElMessage.info('查看漏洞详情：' + row.cve_id)
}

const assignVuln = (row) => {
  ElMessage.info('分配漏洞：' + row.cve_id)
}

onMounted(() => {
  fetchVulns()
})
</script>
