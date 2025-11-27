import type {
  Competitor,
  AnalyzeRequest,
  AnalysisTaskResponse,
  Task,
  Report,
  ReportListItem,
} from '@/types'
import apiClient from './client'

export const competitorApi = {
  // 获取友商列表
  list: async (): Promise<Competitor[]> => {
    return apiClient.get('/competitors')
  },

  // 创建友商
  create: async (data: Omit<Competitor, 'id'>): Promise<Competitor> => {
    return apiClient.post('/competitors', data)
  },

  // 更新友商
  update: async (id: number, data: Partial<Competitor>): Promise<Competitor> => {
    return apiClient.put(`/competitors/${id}`, data)
  },

  // 禁用/启用友商
  toggle: async (id: number, enabled: boolean): Promise<Competitor> => {
    return apiClient.patch(`/competitors/${id}`, { enabled })
  },
}

export const analyzeApi = {
  // 提交分析任务
  submit: async (data: AnalyzeRequest): Promise<AnalysisTaskResponse> => {
    return apiClient.post('/analyze', data)
  },

  // 查询任务状态
  getTaskStatus: async (taskId: string): Promise<Task> => {
    return apiClient.get(`/tasks/${taskId}`)
  },
}

export const reportApi = {
  // 获取报告列表
  list: async (): Promise<ReportListItem[]> => {
    return apiClient.get('/reports')
  },

  // 获取报告详情
  get: async (reportId: string): Promise<Report> => {
    return apiClient.get(`/reports/${reportId}`)
  },

  // 下载 PDF 报告
  download: async (reportId: string): Promise<Blob> => {
    const response = await apiClient.get<Blob>(`/reports/${reportId}/download`, {
      responseType: 'blob',
    })
    return response as unknown as Blob
  },
}
