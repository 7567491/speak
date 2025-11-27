<script setup lang="ts">
import { RouterView, useRoute } from 'vue-router'
import { computed } from 'vue'
import { Document, Histogram, Operation } from '@element-plus/icons-vue'

const route = useRoute()
const activeIndex = computed(() => route.path)
</script>

<template>
  <el-container class="app-container">
    <el-header class="app-header">
      <div class="header-content">
        <div class="logo">
          <h1>友商竞争分析系统</h1>
        </div>
        <el-menu
          :default-active="activeIndex"
          mode="horizontal"
          router
          class="header-menu"
        >
          <el-menu-item index="/">
            <el-icon><Operation /></el-icon>
            <span>竞争分析</span>
          </el-menu-item>
          <el-menu-item index="/history">
            <el-icon><Histogram /></el-icon>
            <span>历史报告</span>
          </el-menu-item>
          <el-menu-item index="/competitors">
            <el-icon><Document /></el-icon>
            <span>友商管理</span>
          </el-menu-item>
        </el-menu>
      </div>
    </el-header>

    <el-main class="app-main">
      <RouterView />
    </el-main>

    <el-footer class="app-footer">
      <p>友商市场活动竞争分析系统 v1.0 - AK 公司内部工具</p>
    </el-footer>
  </el-container>
</template>

<style scoped>
.app-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.app-header {
  background-color: #ffffff;
  border-bottom: 1px solid #e4e7ed;
  padding: 0;
  height: 60px;
  line-height: 60px;
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  height: 100%;
}

.logo h1 {
  margin: 0;
  font-size: 20px;
  color: #303133;
  font-weight: 600;
}

.header-menu {
  border-bottom: none;
}

.app-main {
  padding: 0;
  min-height: calc(100vh - 120px);
}

.app-footer {
  background-color: #ffffff;
  border-top: 1px solid #e4e7ed;
  text-align: center;
  color: #909399;
  font-size: 14px;
  height: 60px;
  line-height: 60px;
}

.app-footer p {
  margin: 0;
}

@media (max-width: 768px) {
  .logo h1 {
    font-size: 16px;
  }

  .header-content {
    flex-direction: column;
    align-items: flex-start;
    padding: 10px 20px;
  }

  .header-menu {
    width: 100%;
  }
}
</style>
