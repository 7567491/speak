import { createRouter, createWebHistory } from 'vue-router'
import AnalyzeView from '../views/AnalyzeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'analyze',
      component: AnalyzeView,
      meta: { title: '竞争分析' },
    },
    {
      path: '/result/:taskId',
      name: 'result',
      component: () => import('../views/ResultView.vue'),
      meta: { title: '分析结果' },
    },
    {
      path: '/history',
      name: 'history',
      component: () => import('../views/HistoryView.vue'),
      meta: { title: '历史报告' },
    },
    {
      path: '/competitors',
      name: 'competitors',
      component: () => import('../views/CompetitorsView.vue'),
      meta: { title: '友商管理' },
    },
  ],
})

// 路由导航守卫 - 设置页面标题
router.beforeEach((to, _from, next) => {
  document.title = `${to.meta.title || '友商竞争分析'} - 友商市场活动竞争分析系统`
  next()
})

export default router
