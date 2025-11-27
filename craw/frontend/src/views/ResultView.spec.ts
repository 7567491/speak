import { describe, it, expect, beforeEach, vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createRouter, createMemoryHistory } from 'vue-router'
import ElementPlus from 'element-plus'
import ResultView from './ResultView.vue'
import { analyzeApi, reportApi } from '@/api'

vi.mock('@/api', () => ({
  analyzeApi: {
    getTaskStatus: vi.fn(),
  },
  reportApi: {
    get: vi.fn(),
    download: vi.fn(),
  },
}))

const router = createRouter({
  history: createMemoryHistory(),
  routes: [
    { path: '/result/:taskId', name: 'result', component: { template: '<div>Result</div>' } },
  ],
})

describe('ResultView', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('displays task progress when processing', async () => {
    const mockTask = {
      id: 'task-123',
      status: 'processing' as const,
      progress: 50,
      message: '正在爬取数据...',
      createdAt: '2025-01-01T00:00:00Z',
    }

    vi.mocked(analyzeApi.getTaskStatus).mockResolvedValue(mockTask)

    router.push('/result/task-123')
    await router.isReady()

    const wrapper = mount(ResultView, {
      global: {
        plugins: [router, ElementPlus],
      },
    })

    await flushPromises()
    await wrapper.vm.$nextTick()

    expect(wrapper.text()).toContain('正在处理')
  })

  it('displays report when task is completed', async () => {
    const mockTask = {
      id: 'task-123',
      status: 'completed' as const,
      progress: 100,
      createdAt: '2025-01-01T00:00:00Z',
    }

    const mockReport = {
      id: 'report-123',
      customerName: '华为',
      competitors: ['AWS', 'Azure'],
      dateRange: {
        start: '2024-01-01',
        end: '2024-12-31',
      },
      participants: [],
      interests: [],
      activities: [],
      createdAt: '2025-01-01T00:00:00Z',
    }

    vi.mocked(analyzeApi.getTaskStatus).mockResolvedValue(mockTask)
    vi.mocked(reportApi.get).mockResolvedValue(mockReport)

    router.push('/result/task-123')
    await router.isReady()

    const wrapper = mount(ResultView, {
      global: {
        plugins: [router, ElementPlus],
      },
    })

    await flushPromises()
    await wrapper.vm.$nextTick()

    // 检查报告标题是否包含客户名称
    expect(wrapper.text()).toContain('华为')
  })

  it('calls API to get task status on mount', async () => {
    const mockTask = {
      id: 'task-123',
      status: 'processing' as const,
      progress: 30,
      createdAt: '2025-01-01T00:00:00Z',
    }

    vi.mocked(analyzeApi.getTaskStatus).mockResolvedValue(mockTask)

    router.push('/result/task-123')
    await router.isReady()

    const wrapper = mount(ResultView, {
      global: {
        plugins: [router, ElementPlus],
      },
    })

    await flushPromises()
    await wrapper.vm.$nextTick()

    expect(analyzeApi.getTaskStatus).toHaveBeenCalledWith('task-123')
  })
})
