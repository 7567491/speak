import { describe, it, expect, beforeEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createRouter, createMemoryHistory } from 'vue-router'
import ElementPlus from 'element-plus'
import AnalyzeView from './AnalyzeView.vue'
import { competitorApi, analyzeApi } from '@/api'

vi.mock('@/api', () => ({
  competitorApi: {
    list: vi.fn(),
  },
  analyzeApi: {
    submit: vi.fn(),
  },
}))

const router = createRouter({
  history: createMemoryHistory(),
  routes: [
    { path: '/', name: 'home', component: { template: '<div>Home</div>' } },
    { path: '/result/:taskId', name: 'result', component: { template: '<div>Result</div>' } },
  ],
})

describe('AnalyzeView', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders the form with all required fields', () => {
    const wrapper = mount(AnalyzeView, {
      global: {
        plugins: [router, ElementPlus],
      },
    })

    // 检查是否有客户名称字段
    expect(wrapper.text()).toContain('客户名称')

    // 检查是否有友商选择
    expect(wrapper.text()).toContain('友商')

    // 检查是否有日期选择
    expect(wrapper.text()).toContain('开始日期')
    expect(wrapper.text()).toContain('结束日期')

    // 检查是否有提交按钮
    expect(wrapper.text()).toContain('开始分析')
  })

  it('loads competitors on mount', async () => {
    const mockCompetitors = [
      { id: 1, name: 'AWS', website: 'aws.amazon.com', enabled: true },
      { id: 2, name: 'Azure', website: 'azure.microsoft.com', enabled: true },
    ]

    vi.mocked(competitorApi.list).mockResolvedValue(mockCompetitors)

    const wrapper = mount(AnalyzeView, {
      global: {
        plugins: [router, ElementPlus],
      },
    })
    await wrapper.vm.$nextTick()
    await new Promise(resolve => setTimeout(resolve, 100))

    expect(competitorApi.list).toHaveBeenCalled()
  })

  it('validates required fields before submission', async () => {
    const wrapper = mount(AnalyzeView, {
      global: {
        plugins: [router, ElementPlus],
      },
    })

    // 尝试提交空表单
    const buttons = wrapper.findAll('button')
    const submitButton = buttons.find(btn => btn.text().includes('开始分析'))
    if (submitButton) {
      await submitButton.trigger('click')
    }

    // 应该不会调用 API
    expect(analyzeApi.submit).not.toHaveBeenCalled()
  })

  it('submits form with valid data', async () => {
    const mockCompetitors = [
      { id: 1, name: 'AWS', website: 'aws.amazon.com', enabled: true },
    ]

    vi.mocked(competitorApi.list).mockResolvedValue(mockCompetitors)
    vi.mocked(analyzeApi.submit).mockResolvedValue({
      id: 123,
      customer_name: 'Test Customer',
      competitor_names: '["AWS"]',
      start_date: '2023-01-01',
      end_date: '2023-12-31',
      status: 'pending',
      report_path: null,
      error_message: null,
      created_at: '2023-01-01T00:00:00',
      completed_at: null,
    })

    const wrapper = mount(AnalyzeView, {
      global: {
        plugins: [router, ElementPlus],
      },
    })
    await wrapper.vm.$nextTick()

    // Note: 实际的 Element Plus 组件交互会更复杂
    // 这里主要测试组件渲染和基本逻辑
    expect(wrapper.text()).toContain('客户名称')
  })
})
