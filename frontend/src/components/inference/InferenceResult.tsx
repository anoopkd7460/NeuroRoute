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
  if (loading) {
    return (
      <div className="min-h-40 flex flex-col items-center justify-center text-slate-400">
        <BrainCircuit
          size={36}
          className="animate-pulse text-indigo-400"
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

  const metrics = result.metrics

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
            className="text-emerald-400"
          />
        ) : (
          <AlertCircle
            size={20}
            className="text-red-400"
          />
        )}

        <span
          className={
            result.success
              ? 'text-emerald-400 font-semibold'
              : 'text-red-400 font-semibold'
          }
        >
          {result.status}
        </span>

      </div>

      <div className="rounded-lg bg-[#0b1220] border border-slate-800 p-4 space-y-3 text-sm">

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

          <p className="text-slate-300 mt-1">
            {result.routing_reason ?? '—'}
          </p>
        </div>

      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">

        {metricCards.map(({ label, value, icon: Icon }) => (
          <div
            key={label}
            className="rounded-lg border border-slate-800 p-3 bg-[#0b1220]"
          >

            <Icon
              size={17}
              className="text-indigo-400"
            />

            <p className="text-xs text-slate-400 mt-2">
              {label}
            </p>

            <p className="text-sm font-semibold mt-1 break-all">
              {value}
            </p>

          </div>
        ))}

      </div>

      {metrics && (
        <div className="flex flex-wrap gap-4 text-xs text-slate-400">
          <span>Attempts: {metrics.total_attempts}</span>
          <span>Retries: {metrics.retry_count}</span>
          <span>Escalations: {metrics.escalation_count}</span>
        </div>
      )}

      {metrics?.cost_uncertain && (
        <p className="text-xs text-amber-400">
          Some provider usage is unknown.
          Estimated cost is incomplete.
        </p>
      )}

      {result.verification && (
        <div className="rounded-lg border border-slate-800 p-4">

          <h4 className="font-semibold text-sm">
            Answer Verification
          </h4>

          <p
            className={`text-sm mt-2 ${
              result.verification.passed
                ? 'text-emerald-400'
                : 'text-red-400'
            }`}
          >
            {result.verification.passed
              ? 'PASSED'
              : 'FAILED'}
            {' · '}
            Score: {result.verification.confidence_score.toFixed(2)}
          </p>

          <div className="h-2 bg-slate-800 rounded-full mt-3 overflow-hidden">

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

          <ul className="mt-3 space-y-1 text-xs text-slate-400">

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
        <div className="rounded-lg bg-[#0b1220] border border-slate-800 p-4">

          <h4 className="font-semibold mb-3">
            Generated Answer
          </h4>

          <div className="markdown-answer break-words text-sm leading-7 text-slate-200">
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
      )}

      {result.sources.length > 0 && (
        <div className="space-y-3">

          <h4 className="font-semibold">
            Retrieved Sources
          </h4>

          {result.sources.map(source => (
            <details
              key={source.chunk_id}
              className="rounded-lg border border-slate-800 p-3 bg-[#0b1220]"
            >

              <summary className="cursor-pointer text-sm text-indigo-300 break-all">
                [{source.source_id}] {source.filename}
                {' · '}Page {source.page_number}
              </summary>

              <p className="text-xs text-slate-500 mt-3">
                {source.retrieval_method}
                {' · '}
                {source.cited ? 'Cited' : 'Not cited'}
              </p>

              <p className="text-sm text-slate-300 mt-3 whitespace-pre-wrap">
                {source.text}
              </p>

            </details>
          ))}

        </div>
      )}

      {result.errors.length > 0 && (
        <div className="rounded-lg border border-amber-900 bg-amber-950/20 p-4">

          <h4 className="font-semibold text-sm text-amber-300">
            Execution Diagnostics
          </h4>

          {result.errors.map((error, index) => (
            <p
              key={index}
              className="text-xs text-amber-300 mt-2 break-words"
            >
              {error}
            </p>
          ))}

        </div>
      )}

    </div>
  )
}