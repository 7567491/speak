// API 相关类型定义

export interface Competitor {
  id: number
  name: string
  website: string
  enabled: boolean
}

export interface AnalyzeRequest {
  customer_name: string
  competitor_names: string[]
  start_date: string
  end_date: string
}

export interface AnalysisTaskResponse {
  id: number
  customer_name: string
  competitor_names: string
  start_date: string | null
  end_date: string | null
  status: string
  current_step: string | null
  progress: number
  report_path: string | null
  error_message: string | null
  created_at: string
  completed_at: string | null
}

export interface Task {
  id: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  progress: number
  message?: string
  createdAt: string
  completedAt?: string
}

export interface Participant {
  id: number
  name: string
  title: string
}

export interface Interest {
  id: number
  topic: string
  weight: number
}

export interface Activity {
  id: number
  competitorId: number
  competitorName: string
  customerId: number
  title: string
  date: string
  url: string
  crawledAt: string
}

export interface Report {
  id: string
  customerName: string
  competitors: string[]
  dateRange: {
    start: string
    end: string
  }
  participants: Participant[]
  interests: Interest[]
  activities: Activity[]
  createdAt: string
  pdfUrl?: string
}

export interface ReportListItem {
  id: string
  customerName: string
  competitors: string[]
  dateRange: string
  createdAt: string
  status: 'pending' | 'completed' | 'failed'
}
