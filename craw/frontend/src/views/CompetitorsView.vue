<template>
  <div class="competitors-view">
    <el-card>
      <template #header>
        <div class="header">
          <h2>友商管理</h2>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            添加友商
          </el-button>
        </div>
      </template>

      <el-table v-loading="loading" :data="competitors" style="width: 100%">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="名称" width="200" />
        <el-table-column prop="website" label="网站" min-width="300" />
        <el-table-column prop="enabled" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.enabled ? 'success' : 'info'">
              {{ row.enabled ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button
              size="small"
              :type="row.enabled ? 'warning' : 'success'"
              @click="handleToggle(row)"
            >
              {{ row.enabled ? '禁用' : '启用' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="isEditing ? '编辑友商' : '添加友商'"
      width="500px"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="rules"
        label-width="80px"
      >
        <el-form-item label="名称" prop="name">
          <el-input v-model="formData.name" placeholder="例如：AWS" />
        </el-form-item>
        <el-form-item label="网站" prop="website">
          <el-input v-model="formData.website" placeholder="例如：aws.amazon.com" />
        </el-form-item>
        <el-form-item label="状态" prop="enabled">
          <el-switch v-model="formData.enabled" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { competitorApi } from '@/api'
import type { Competitor } from '@/types'

const loading = ref(false)
const competitors = ref<Competitor[]>([])
const dialogVisible = ref(false)
const isEditing = ref(false)
const submitting = ref(false)
const formRef = ref<FormInstance>()
const currentId = ref<number | null>(null)

const formData = ref({
  name: '',
  website: '',
  enabled: true,
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入友商名称', trigger: 'blur' }],
  website: [{ required: true, message: '请输入网站地址', trigger: 'blur' }],
}

const loadCompetitors = async () => {
  loading.value = true
  try {
    competitors.value = await competitorApi.list()
  } catch (error) {
    ElMessage.error('加载友商列表失败')
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEditing.value = false
  currentId.value = null
  formData.value = {
    name: '',
    website: '',
    enabled: true,
  }
  dialogVisible.value = true
}

const handleEdit = (row: Competitor) => {
  isEditing.value = true
  currentId.value = row.id
  formData.value = {
    name: row.name,
    website: row.website,
    enabled: row.enabled,
  }
  dialogVisible.value = true
}

const handleToggle = async (row: Competitor) => {
  try {
    await competitorApi.toggle(row.id, !row.enabled)
    ElMessage.success(row.enabled ? '禁用成功' : '启用成功')
    loadCompetitors()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      if (isEditing.value && currentId.value) {
        await competitorApi.update(currentId.value, formData.value)
        ElMessage.success('更新成功')
      } else {
        await competitorApi.create(formData.value)
        ElMessage.success('添加成功')
      }
      dialogVisible.value = false
      loadCompetitors()
    } catch (error) {
      ElMessage.error('操作失败')
    } finally {
      submitting.value = false
    }
  })
}

onMounted(() => {
  loadCompetitors()
})
</script>

<style scoped>
.competitors-view {
  padding: 24px;
  max-width: 1200px;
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
</style>
