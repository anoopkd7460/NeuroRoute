export type Modality =
  | 'TEXT'
  | 'DOCUMENT'
  | 'IMAGE'
  | 'AUDIO'

export type ExecutionStatus =
  | 'PENDING'
  | 'RUNNING'
  | 'SUCCESS'
  | 'FAILED'
  | 'SKIPPED'
  | 'BUDGET_EXCEEDED'

export interface TokenUsage {
  input_tokens: number
  output_tokens: number
  total_tokens: number
}

export interface ExecutionConstraints {
  max_cost_usd: number
  max_latency_seconds: number
  max_output_tokens: number
  allow_escalation: boolean
}

export interface ExecutionMetrics {
  latency_ms: number | null
  estimated_cost_usd: number | null
  token_usage: TokenUsage | null
  retry_count: number
  escalation_count: number
  total_attempts: number
  cost_uncertain: boolean
  budget_exceeded: boolean
  deadline_exceeded: boolean
}

export interface ExecutionRecord {
  execution_id: string
  created_at: string
  success: boolean
  status: ExecutionStatus
  route: string | null
  selected_model: string | null
  latency_ms: number | null
  estimated_cost_usd: number | null
  total_tokens: number | null
  retry_count: number
  escalation_count: number
}

export interface MetricsSummary {
  total_executions: number
  successful_executions: number
  failed_executions: number
  success_rate: number
  average_latency_ms: number | null
  average_cost_usd: number | null
  total_estimated_cost_usd: number
  total_known_tokens: number
  total_retries: number
  total_escalations: number
  known_cost_executions: number
  unknown_cost_executions: number
  known_token_executions: number
  unknown_token_executions: number

  route_distribution: {
    route: string | null
    count: number
  }[]

  model_distribution: {
    selected_model: string | null
    count: number
  }[]
}