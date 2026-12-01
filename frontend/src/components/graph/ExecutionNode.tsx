import {
  Handle,
  Position,
} from '@xyflow/react'

import type { NodeProps } from '@xyflow/react'

import {
  Play,
  BrainCircuit,
  Database,
  Search,
  GitMerge,
  ShieldCheck,
  ArrowUpRight,
  Flag,
  Image,
  Mic,
  FileCheck,
  Workflow,
} from 'lucide-react'

import type { FlowExecutionNode } from './graphLayout'

const icons = {
  START: Play,
  MODEL_INFERENCE: BrainCircuit,
  VECTOR_RETRIEVAL: Database,
  KEYWORD_RETRIEVAL: Search,
  RETRIEVAL_FUSION: GitMerge,
  VERIFICATION: ShieldCheck,
  ESCALATION: ArrowUpRight,
  TERMINATION: Flag,
  VISION_INFERENCE: Image,
  AUDIO_TRANSCRIPTION: Mic,
  MEDIA_VALIDATION: FileCheck,
}

const statusColors: Record<string, string> = {
  SUCCESS: '#4ade80',
  FAILED: '#f87171',
  RUNNING: '#60a5fa',
  SKIPPED: '#64748b',
  PENDING: '#fbbf24',
  BUDGET_EXCEEDED: '#fb923c',
}

export default function ExecutionNode({
  data,
  selected,
}: NodeProps<FlowExecutionNode>) {
  const { graphNode, result } = data

  const status = result?.status ?? graphNode.status

  const color = statusColors[status] ?? '#64748b'

  const Icon =
    icons[graphNode.node_type as keyof typeof icons]
    ?? Workflow

  const model = result?.model_id ?? graphNode.model_id

  return (
    <div
      className="rounded-xl bg-[#111a2b] p-4 text-slate-200"
      style={{
        width: 240,
        border: `1.5px solid ${color}`,
        opacity: status === 'SKIPPED' ? 0.65 : 1,
        boxShadow: selected
          ? `0 0 0 2px ${color}`
          : undefined,
      }}
    >
      {graphNode.node_type !== 'START' && (
        <Handle
          type="target"
          position={Position.Top}
          style={{
            background: color,
            border: 'none',
          }}
        />
      )}

      <div className="flex items-center gap-2">
        <Icon size={18} style={{ color }} />

        <span className="text-sm font-semibold">
          {graphNode.display_name || graphNode.node_type}
        </span>
      </div>

      <div
        className="flex items-center gap-2 mt-2 text-xs"
        style={{ color }}
      >
        <span
          className="w-2 h-2 rounded-full"
          style={{ background: color }}
        />

        {status}
      </div>

      {model && (
        <p className="text-xs text-slate-400 break-all mt-2">
          {model}
        </p>
      )}

      {result && status !== 'SKIPPED' && (
        <div className="mt-3 pt-2 border-t border-slate-700 space-y-1">

          <div className="flex justify-between text-xs">
            <span className="text-slate-400">
              Latency
            </span>

            <span>
              {result.latency_ms.toFixed(2)} ms
            </span>
          </div>

          {result.estimated_cost != null && (
            <div className="flex justify-between text-xs">

              <span className="text-slate-400">
                Cost
              </span>

              <span>
                ${result.estimated_cost.toFixed(8)}
              </span>

            </div>
          )}

          {result.verification && (
            <div
              className="text-xs"
              style={{
                color: result.verification.passed
                  ? '#4ade80'
                  : '#f87171',
              }}
            >
              Verification:{' '}

              {result.verification.passed
                ? 'PASSED'
                : 'FAILED'}

              {' · '}

              {result.verification.confidence_score.toFixed(2)}
            </div>
          )}

        </div>
      )}

      {graphNode.node_type !== 'TERMINATION' && (
        <Handle
          type="source"
          position={Position.Bottom}
          style={{
            background: color,
            border: 'none',
          }}
        />
      )}
    </div>
  )
}