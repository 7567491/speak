<template>
  <div class="history-view">
    <el-card>
      <template #header>
        <div class="header">
          <h2>历史报告</h2>
          <el-button type="primary" @click="loadReports">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </template>

      <el-table
        v-loading="loading"
        :data="reports"
        style="width: 100%"
        @row-click="handleRowClick"
      >
        <el-table-column prop="customerName" label="客户名称" width="200" />
        <el-table-column prop="competitors" label="友商" min-width="200">
          <template #default="{ row }">
            {{ row.competitors.join('、') }}
          </template>
        </el-table-column>
        <el-table-column prop="dateRange" label="时间范围" width="220" />
        <el-table-column prop="createdAt" label="创建时间" width="180" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'completed'" type="success">已完成</el-tag>
            <el-tag v-else-if="row.status === 'pending'" type="warning">处理中</el-tag>
            <el-tag v-else type="danger">失败</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 'completed'"
              type="primary"
              size="small"
              @click.stop="handleDownload(row)"
            >
              下载
            </el-button>
            <el-button
              v-else-if="row.status === 'pending'"
              type="info"
              size="small"
              @click.stop="handleView(row)"
            >
              查看
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="!loading && reports.length === 0" description="暂无历史报告" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { reportApi } from '@/api'
import type { ReportListItem } from '@/types'

const router = useRouter()
const loading = ref(false)
const reports = ref<ReportListItem[]>([])

const loadReports = async () => {
  loading.value = true
  try {
    reports.value = await reportApi.list()
  } catch (error) {
    ElMessage.error('加载报告列表失败')
  } finally {
    loading.value = false
  }
}

const handleRowClick = (row: ReportListItem) => {
  if (row.status === 'completed' || row.status === 'pending') {
    router.push({
      name: 'result',
      params: { taskId: row.id },
    })
  }
}

const handleView = (row: ReportListItem) => {
  router.push({
    name: 'result',
    params: { taskId: row.id },
  })
}

const handleDownload = async (row: ReportListItem) => {
  try {
    const blob = await reportApi.download(row.id)
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${row.customerName}-竞争分析报告.pdf`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('下载成功')
  } catch (error) {
    ElMessage.error('下载失败')
  }
}

onMounted(() => {
  loadReports()
})
</script>

<style scoped>
.history-view {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header h2 {
  margin: 0;
  font-size: 24px;
}

:deep(.el-table__row) {
  cursor: pointer;
}

:deep(.el-table__row:hover) {
  background-color: #f5f7fa;
}
</style>
