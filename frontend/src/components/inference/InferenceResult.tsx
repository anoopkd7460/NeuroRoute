import ResourceMeters from './ResourceMeters'
import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

import {
  BrainCircuit,
  CheckCircle2,
  AlertCircle,
  Timer,
  Wallet,
  Database,
} from 'lucide-react'

import type {
  InferenceResponse,
} from '../../types/api'

interface Props {
  result: InferenceResponse | null
  loading: boolean
}

export default function InferenceResult({
  result,
  loading,
}: Props) {
  const [copyStatus, setCopyStatus] = useState('')

  async function copyAnswer(answer: string) {
    try {
      await navigator.clipboard.writeText(answer)
      setCopyStatus('Copied')
    } catch {
      setCopyStatus('Unable to copy')
    }
  }

  if (loading) {
    return (
      <div className="min-h-40 flex flex-col items-center justify-center text-slate-600">
        <BrainCircuit
          size={36}
          className="animate-pulse text-indigo-600"
        />

        <p className="mt-4 text-sm">
          Processing inference request...
        </p>
      </div>
    )
  }

  if (!result) {
    return (
      <div className="min-h-40 flex flex-col items-center justify-center text-slate-500">
        <BrainCircuit size={36} />

        <p className="mt-4 text-sm">
          Awaiting inference result
        </p>
      </div>
    )
  }

  const metrics = result.metrics as (
    NonNullable<InferenceResponse['metrics']> & {
      accounted_cost_usd?: number | null
      max_cost_usd?: number | null
      max_latency_seconds?: number | null
    }
  ) | null | undefined

  const metricCards = [
    {
      label: 'Latency',
      value: metrics?.latency_ms != null
        ? `${metrics.latency_ms.toFixed(2)} ms`
        : 'Unknown',
      icon: Timer,
    },
    {
      label: 'Estimated Cost',
      value: metrics?.estimated_cost_usd != null
        ? `$${metrics.estimated_cost_usd.toFixed(8)}`
        : 'Unknown',
      icon: Wallet,
    },
    {
      label: 'Tokens',
      value: metrics?.token_usage?.total_tokens
        ?? 'Unknown',
      icon: Database,
    },
  ]

  return (
    <div className="space-y-5 mt-4">

      <div className="flex items-center gap-2">

        {result.success ? (
          <CheckCircle2
            size={20}
            className="text-emerald-700"
          />
        ) : (
          <AlertCircle
            size={20}
            className="text-red-600"
          />
        )}

        <span
          className={
            result.success
              ? 'text-emerald-700 font-semibold'
              : 'text-red-600 font-semibold'
          }
        >
          {result.status}
        </span>

      </div>

      <div className="rounded-lg bg-[#f8f8fc] border border-slate-200 p-4 space-y-3 text-sm">

        <div>
          <p className="text-xs text-slate-500">
            Execution ID
          </p>

          <p className="break-all">
            {result.execution_id}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">
            Selected Model
          </p>

          <p>{result.selected_model ?? '—'}</p>
        </div>

        <div className="grid grid-cols-3 gap-3">

          <div>
            <p className="text-xs text-slate-500">
              Route
            </p>

            {result.route ?? '—'}
          </div>

          <div>
            <p className="text-xs text-slate-500">
              Complexity
            </p>

            {result.complexity ?? '—'}
          </div>

          <div>
            <p className="text-xs text-slate-500">
              Risk
            </p>

            {result.risk_level ?? '—'}
          </div>

        </div>

        <div>
          <p className="text-xs text-slate-500">
            Routing Explanation
          </p>

          <p className="text-slate-700 mt-1">
            {result.routing_reason ?? '—'}
          </p>
        </div>

      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">

        {metricCards.map(({ label, value, icon: Icon }) => (
          <div
            key={label}
            className="rounded-lg border border-slate-200 p-3 bg-[#f8f8fc]"
          >

            <Icon
              size={17}
              className="text-indigo-600"
            />

            <p className="text-xs text-slate-600 mt-2">
              {label}
            </p>

            <p className="text-sm font-semibold mt-1 break-all">
              {value}
            </p>

          </div>
        ))}

      </div>

      {metrics && (
        <div className="flex flex-wrap gap-4 text-xs text-slate-600">
          <span>Attempts: {metrics.total_attempts}</span>
          <span>Retries: {metrics.retry_count}</span>
          <span>Escalations: {metrics.escalation_count}</span>
        </div>
      )}

      {metrics && (
        <ResourceMeters
          costUsed={metrics.accounted_cost_usd}
          costLimit={metrics.max_cost_usd}
          latencyMs={metrics.latency_ms}
          latencyLimit={metrics.max_latency_seconds}
          costUncertain={metrics.cost_uncertain}
        />
      )}

      {metrics?.cost_uncertain && (
        <p className="text-xs text-amber-700">
          Some provider usage is unknown.
          Estimated cost is incomplete.
        </p>
      )}

      {result.verification && (
        <div className="rounded-lg border border-slate-200 p-4">

          <h4 className="font-semibold text-sm">
            Answer Verification
          </h4>

          <p
            className={`text-sm mt-2 ${
              result.verification.passed
                ? 'text-emerald-700'
                : 'text-red-600'
            }`}
          >
            {result.verification.passed
              ? 'PASSED'
              : 'FAILED'}
            {' · '}
            Score: {result.verification.confidence_score.toFixed(2)}
          </p>

          <div className="h-2 bg-slate-200 rounded-full mt-3 overflow-hidden">

            <div
              className={
                result.verification.passed
                  ? 'h-full bg-emerald-500'
                  : 'h-full bg-red-500'
              }
              style={{
                width: `${
                  result.verification.confidence_score * 100
                }%`,
              }}
            />

          </div>

          <ul className="mt-3 space-y-1 text-xs text-slate-600">

            {result.verification.reasons?.map((reason, index) => (
              <li key={index}>
                • {reason}
              </li>
            ))}

          </ul>

          <p className="text-xs text-slate-500 mt-3">
            Verification scores are automated estimates,
            not guarantees of factual accuracy.
          </p>

        </div>
      )}

      {result.answer && (
        <section className="nr-generated-answer">

          <div className="nr-answer-header">
            <h4>Generated Answer</h4>

            <button
              type="button"
              className="nr-action-button"
              onClick={() => copyAnswer(result.answer!)}
            >
              {copyStatus === 'Copied'
                ? 'Copied'
                : 'Copy answer'}
            </button>

            {copyStatus === 'Unable to copy' && (
              <span role="status" className="text-xs">
                Unable to copy
              </span>
            )}
          </div>

          <div
            className="nr-response-viewport"
            tabIndex={0}
            role="region"
            aria-label="Scrollable generated response"
          >
            <div className="markdown-answer text-sm leading-7">
              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                skipHtml
                disallowedElements={['img', 'a']}
                unwrapDisallowed
              >
                {result.answer}
              </ReactMarkdown>
            </div>
          </div>

          <div className="nr-response-footer">
            <span>Complete generated response</span>
            <span>Scroll to explore</span>
          </div>

        </section>
      )}

      {result.sources.length > 0 && (
        <div className="space-y-3">

          <h4 className="font-semibold">
            Retrieved Sources
          </h4>

          {result.sources.map(source => (
            <details
              key={source.chunk_id}
              className="rounded-lg border border-slate-200 p-3 bg-[#f8f8fc]"
            >

              <summary className="cursor-pointer text-sm text-indigo-700 break-all">
                [{source.source_id}] {source.filename}
                {' · '}Page {source.page_number}
              </summary>

              <p className="text-xs text-slate-500 mt-3">
                {source.retrieval_method}
                {' · '}
                {source.cited ? 'Cited' : 'Not cited'}
              </p>

              <p className="text-sm text-slate-700 mt-3 whitespace-pre-wrap">
                {source.text}
              </p>

            </details>
          ))}

        </div>
      )}

      {result.errors.length > 0 && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-4">

          <h4 className="font-semibold text-sm text-amber-800">
            Execution Diagnostics
          </h4>

          {result.errors.map((error, index) => (
            <p
              key={index}
              className="text-xs text-amber-800 mt-2 break-words"
            >
              {error}
            </p>
          ))}

        </div>
      )}

    </div>
  )
}