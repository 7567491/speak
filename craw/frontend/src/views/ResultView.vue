<template>
  <div class="result-view">
    <el-card v-if="loading" class="loading-card">
      <div class="loading-content">
        <el-icon class="is-loading" :size="40"><Loading /></el-icon>
        <p>加载中...</p>
      </div>
    </el-card>

    <el-card v-else-if="task && task.status !== 'completed'" class="progress-card">
      <template #header>
        <div class="progress-header">
          <h2>正在处理分析任务</h2>
          <el-tag v-if="task.status === 'processing'" type="success" effect="dark">
            处理中
          </el-tag>
          <el-tag v-else-if="task.status === 'pending'" type="info">
            等待中
          </el-tag>
          <el-tag v-else-if="task.status === 'failed'" type="danger">
            失败
          </el-tag>
        </div>
      </template>

      <div class="progress-content">
        <!-- 当前步骤描述 -->
        <div v-if="task.current_step" class="current-step">
          <el-icon class="is-loading" :size="20" color="#409eff">
            <Loading />
          </el-icon>
          <span>{{ task.current_step }}</span>
        </div>

        <!-- 进度条 -->
        <el-progress
          :percentage="task.progress || 0"
          :status="task.status === 'failed' ? 'exception' : undefined"
          :stroke-width="12"
        />

        <!-- 处理步骤列表 -->
        <div class="steps-container">
          <el-steps :active="getActiveStep(task.progress)" direction="vertical" :space="80">
            <el-step
              title="🚀 初始化分析任务"
              :description="getStepDescription(0, 10, task.progress)"
            />
            <el-step
              title="🕷️ 爬取友商活动数据"
              :description="getStepDescription(10, 50, task.progress)"
            />
            <el-step
              title="🤖 AI智能分析"
              :description="getStepDescription(50, 85, task.progress)"
            />
            <el-step
              title="📄 生成PDF报告"
              :description="getStepDescription(85, 100, task.progress)"
            />
          </el-steps>
        </div>

        <p class="progress-hint">
          {{ task.status === 'processing' ? '预计还需要 1-2 分钟...' : '任务已提交，等待处理...' }}
        </p>
      </div>
    </el-card>

    <div v-else-if="report" class="report-container">
      <el-card class="report-header">
        <div class="header-content">
          <div>
            <h2>{{ report.customerName }} - 竞争分析报告</h2>
            <p class="subtitle">
              分析时间：{{ report.dateRange.start }} 至 {{ report.dateRange.end }}
            </p>
            <p class="subtitle">
              友商：{{ report.competitors.join('、') }}
            </p>
          </div>
          <el-button type="primary" size="large" @click="handleDownload">
            <el-icon><Download /></el-icon>
            下载 PDF 报告
          </el-button>
        </div>
      </el-card>

      <el-row :gutter="20">
        <el-col :xs="24" :sm="12">
          <el-card class="section-card">
            <template #header>
              <h3>参与人员 ({{ report.participants.length }})</h3>
            </template>
            <el-table :data="report.participants" style="width: 100%">
              <el-table-column prop="name" label="姓名" />
              <el-table-column prop="title" label="职位" />
            </el-table>
          </el-card>
        </el-col>

        <el-col :xs="24" :sm="12">
          <el-card class="section-card">
            <template #header>
              <h3>兴趣分析</h3>
            </template>
            <div v-for="interest in report.interests" :key="interest.id" class="interest-item">
              <div class="interest-header">
                <span>{{ interest.topic }}</span>
                <span class="interest-weight">{{ interest.weight }}%</span>
              </div>
              <el-progress :percentage="interest.weight" :show-text="false" />
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-card class="section-card">
        <template #header>
          <h3>活动统计 ({{ report.activities.length }})</h3>
        </template>
        <el-table :data="report.activities" style="width: 100%">
          <el-table-column prop="competitorName" label="友商" width="120" />
          <el-table-column prop="title" label="活动标题" />
          <el-table-column prop="date" label="日期" width="120" />
          <el-table-column label="链接" width="80">
            <template #default="{ row }">
              <el-link :href="row.url" target="_blank" type="primary">查看</el-link>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>

    <el-empty v-else description="没有找到报告数据" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Loading, Download } from '@element-plus/icons-vue'
import { analyzeApi, reportApi } from '@/api'
import type { AnalysisTaskResponse, Report } from '@/types'

const route = useRoute()
const loading = ref(true)
const task = ref<AnalysisTaskResponse | null>(null)
const report = ref<Report | null>(null)
let pollingInterval: number | null = null

const loadTaskStatus = async () => {
  const taskId = route.params.taskId as string
  if (!taskId) return

  try {
    task.value = await analyzeApi.getTaskStatus(taskId)

    if (task.value.status === 'completed') {
      await loadReport(taskId)
      stopPolling()
    } else if (task.value.status === 'failed') {
      ElMessage.error('分析任务失败')
      stopPolling()
    }
  } catch (error) {
    ElMessage.error('获取任务状态失败')
  }
}

const getActiveStep = (progress: number): number => {
  if (progress < 10) return 0
  if (progress < 50) return 1
  if (progress < 85) return 2
  if (progress < 100) return 3
  return 4
}

const getStepDescription = (startProgress: number, endProgress: number, currentProgress: number): string => {
  if (currentProgress < startProgress) {
    return '等待中...'
  } else if (currentProgress >= startProgress && currentProgress < endProgress) {
    return '进行中...'
  } else {
    return '已完成 ✓'
  }
}

const loadReport = async (taskId: string) => {
  try {
    report.value = await reportApi.get(taskId)
  } catch (error) {
    ElMessage.error('获取报告失败')
  }
}

const startPolling = () => {
  pollingInterval = window.setInterval(() => {
    loadTaskStatus()
  }, 3000)
}

const stopPolling = () => {
  if (pollingInterval) {
    clearInterval(pollingInterval)
    pollingInterval = null
  }
}

const handleDownload = async () => {
  try {
    const taskId = route.params.taskId as string
    const blob = await reportApi.download(taskId)
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${report.value?.customerName}-竞争分析报告.pdf`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('下载成功')
  } catch (error) {
    ElMessage.error('下载失败')
  }
}

onMounted(async () => {
  await loadTaskStatus()
  loading.value = false

  if (task.value && task.value.status === 'processing') {
    startPolling()
  }
})

onUnmounted(() => {
  stopPolling()
})
</script>

<style scoped>
.result-view {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.loading-card,
.progress-card {
  margin-top: 20px;
}

.loading-content {
  text-align: center;
  padding: 40px;
}

.loading-content p {
  margin-top: 16px;
  color: #606266;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.progress-header h2 {
  margin: 0;
}

.progress-content {
  padding: 20px;
}

.current-step {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
  padding: 12px;
  background-color: #ecf5ff;
  border-radius: 4px;
  font-size: 15px;
  font-weight: 500;
  color: #409eff;
}

.steps-container {
  margin: 30px 0 20px 0;
  padding: 20px;
  background-color: #fafafa;
  border-radius: 8px;
}

.progress-message {
  margin: 16px 0;
  text-align: center;
  color: #606266;
}

.progress-hint {
  margin-top: 20px;
  text-align: center;
  color: #909399;
  font-size: 14px;
}

.report-container {
  margin-top: 20px;
}

.report-header {
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.header-content h2 {
  margin: 0 0 8px 0;
  font-size: 24px;
}

.subtitle {
  margin: 4px 0;
  color: #909399;
  font-size: 14px;
}

.section-card {
  margin-bottom: 20px;
}

.section-card h3 {
  margin: 0;
  font-size: 18px;
}

.interest-item {
  margin-bottom: 16px;
}

.interest-item:last-child {
  margin-bottom: 0;
}

.interest-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.interest-weight {
  font-weight: bold;
  color: #409eff;
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
