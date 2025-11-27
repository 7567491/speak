<template>
  <div class="analyze-view">
    <el-card class="analyze-card">
      <template #header>
        <div class="card-header">
          <h2>友商竞争分析</h2>
          <p class="subtitle">分析友商的市场活动和联合 PR，自动生成竞争情报报告</p>
        </div>
      </template>

      <el-form
        ref="formRef"
        :model="formData"
        :rules="rules"
        label-width="120px"
        size="large"
      >
        <el-form-item label="客户名称" prop="customerName">
          <el-input
            v-model="formData.customerName"
            placeholder="请输入客户公司名称，例如：华为、中国银行"
            clearable
          />
        </el-form-item>

        <el-form-item label="云厂商" prop="competitorIds">
          <el-select
            v-model="formData.competitorIds"
            multiple
            placeholder="请选择要分析的云厂商"
            style="width: 100%"
            :loading="loading"
          >
            <el-option
              v-for="competitor in competitors"
              :key="competitor.id"
              :label="competitor.name"
              :value="competitor.id"
              :disabled="!competitor.enabled"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="开始日期" prop="startDate">
          <el-date-picker
            v-model="formData.startDate"
            type="date"
            placeholder="选择开始日期"
            style="width: 100%"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>

        <el-form-item label="结束日期" prop="endDate">
          <el-date-picker
            v-model="formData.endDate"
            type="date"
            placeholder="选择结束日期"
            style="width: 100%"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            size="large"
            :loading="submitting"
            @click="handleSubmit"
          >
            <el-icon v-if="!submitting"><Search /></el-icon>
            开始分析
          </el-button>
          <el-button size="large" @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { competitorApi, analyzeApi } from '@/api'
import type { Competitor } from '@/types'

const router = useRouter()
const formRef = ref<FormInstance>()
const loading = ref(false)
const submitting = ref(false)
const competitors = ref<Competitor[]>([])

// 获取今天的日期
const getTodayDate = () => {
  const today = new Date()
  const year = today.getFullYear()
  const month = String(today.getMonth() + 1).padStart(2, '0')
  const day = String(today.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

const formData = ref({
  customerName: 'Mobivista',
  competitorIds: [1] as number[], // AWS默认ID为1
  startDate: '2023-01-01',
  endDate: getTodayDate(),
})

const rules: FormRules = {
  customerName: [
    { required: true, message: '请输入客户名称', trigger: 'blur' },
  ],
  competitorIds: [
    {
      required: true,
      message: '请选择至少一个云厂商',
      trigger: 'change',
      type: 'array',
      min: 1,
    },
  ],
  startDate: [
    { required: true, message: '请选择开始日期', trigger: 'change' },
  ],
  endDate: [
    { required: true, message: '请选择结束日期', trigger: 'change' },
  ],
}

const loadCompetitors = async () => {
  loading.value = true
  try {
    competitors.value = await competitorApi.list()
  } catch (error) {
    ElMessage.error('加载云厂商列表失败')
  } finally {
    loading.value = false
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    // 验证日期范围
    if (formData.value.startDate > formData.value.endDate) {
      ElMessage.error('开始日期不能晚于结束日期')
      return
    }

    submitting.value = true
    try {
      // 将competitor IDs转换为names
      const selectedCompetitors = competitors.value.filter(c =>
        formData.value.competitorIds.includes(c.id)
      )
      const competitorNames = selectedCompetitors.map(c => c.name)

      const result = await analyzeApi.submit({
        customer_name: formData.value.customerName,
        competitor_names: competitorNames,
        start_date: formData.value.startDate,
        end_date: formData.value.endDate,
      })

      ElMessage.success('分析任务已提交')

      // 跳转到结果页面
      router.push({
        name: 'result',
        params: { taskId: result.id },
      })
    } catch (error) {
      ElMessage.error('提交失败，请重试')
    } finally {
      submitting.value = false
    }
  })
}

const handleReset = () => {
  formRef.value?.resetFields()
}

onMounted(() => {
  loadCompetitors()
})
</script>

<style scoped>
.analyze-view {
  padding: 24px;
  max-width: 800px;
  margin: 0 auto;
}

.analyze-card {
  margin-top: 20px;
}

.card-header h2 {
  margin: 0 0 8px 0;
  font-size: 24px;
  color: #303133;
}

.subtitle {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.el-form {
  margin-top: 20px;
}
</style>
