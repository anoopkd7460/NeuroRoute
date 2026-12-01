import type {
  ExecutionStatus,
  ExecutionMetrics,
  ExecutionRecord,
} from './index'

import type {
  ExecutionGraphData,
  ExecutionNodeResult,
  NodeVerification,
} from './graph'

export interface HealthResponse {
  status: string
  service: string
  version: string
  environment: string
  timestamp: string
}

export interface DocumentRecord {
  document_id: string
  filename: string
  content_type: string
  size_bytes: number
  sha256: string
  page_count: number
  chunk_count: number
  created_at: string
}

export interface DocumentUploadResponse {
  success: boolean
  duplicate: boolean
  document: DocumentRecord
}

export interface SourceReference {
  source_id: string
  document_id: string
  chunk_id: string
  filename: string
  page_number: number
  text: string
  retrieval_method: string
  score: number
  rank: number
  cited: boolean
}

export interface VerificationResponse
  extends NodeVerification {
  reasons?: string[]
}

export interface InferenceResponse {
  success: boolean
  execution_id: string
  status: ExecutionStatus
  answer: string | null
  route: string | null
  routing_reason: string | null
  selected_model: string | null
  complexity: string | null
  risk_level: string | null
  verification: VerificationResponse | null
  metrics: ExecutionMetrics | null
  graph: ExecutionGraphData
  sources: SourceReference[]
  errors: string[]
  node_results: Record<string, ExecutionNodeResult>
  completed_nodes: string[]
  failed_nodes: string[]
  skipped_nodes: string[]
}

export interface ExecutionHistoryResponse {
  count: number
  executions: ExecutionRecord[]
}

export interface ExecutionTrace {
  execution_id: string
  created_at: string
  success: boolean
  status: ExecutionStatus
  route: string | null
  routing_reason: string | null
  selected_model: string | null
  complexity: string | null
  risk_level: string | null
  verification: VerificationResponse | null
  metrics: ExecutionMetrics | null
  graph: ExecutionGraphData
  node_results: Record<string, ExecutionNodeResult>
  completed_nodes: string[]
  failed_nodes: string[]
  skipped_nodes: string[]
  source_count: number
  error_count: number
}

export interface ModelInformation {
  model_id: string
  provider: string
  display_name: string
  model_tier: string
  capabilities: string[]
  context_limit: number
  max_completion_tokens: number
  enabled: boolean
  billing_unit: string
}

export interface ModelsResponse {
  success: boolean
  count: number
  models: ModelInformation[]
}