import type { ExecutionStatus, TokenUsage } from './index'

export interface GraphNode {
  node_id: string
  node_type: string
  display_name: string
  model_id?: string | null
  dependencies: string[]
  estimated_cost: number
  status: ExecutionStatus
  configuration?: Record<string, unknown>
}

export interface GraphEdge {
  source: string
  target: string
  condition: 'ALWAYS' | 'PASSED' | 'FAILED'
}

export interface ExecutionGraphData {
  graph_id: string
  nodes: GraphNode[]
  edges: GraphEdge[]
  entry_node: string
  terminal_node: string
  route: string
  routing_reason: string
  selected_model: string
  escalation_model?: string | null
  estimated_cost: number
  estimated_max_path_cost: number
  planning_latency_ms: number
  metadata: Record<string, unknown>
}

export interface NodeVerification {
  passed: boolean
  confidence_score: number
  escalation_required: boolean
  verification_type?: string
}

export interface ExecutionNodeResult {
  node_id: string
  status: ExecutionStatus
  model_id?: string | null
  latency_ms: number
  estimated_cost?: number | null
  token_usage?: TokenUsage | null
  retry_count: number
  finish_reason?: string | null
  verification?: NodeVerification | null
  has_error?: boolean
}

export interface GraphNodeData extends Record<string, unknown> {
  graphNode: GraphNode
  result?: ExecutionNodeResult
}