import { useCallback, useEffect, useState } from 'react'

import {
  History,
  RefreshCw,
  Workflow,
} from 'lucide-react'

import ExecutionGraph from '../components/graph/ExecutionGraph'

import {
  getExecutions,
  getExecution,
  getErrorMessage,
} from '../services/api'

import type {
  ExecutionRecord,
} from '../types'

import type {
  ExecutionTrace,
} from '../types/api'

export default function Executions() {
  const [executions, setExecutions] =
    useState<ExecutionRecord[]>([])

  const [selected, setSelected] =
    useState<ExecutionTrace | null>(null)

  const [loading, setLoading] = useState(true)

  const [detailLoading, setDetailLoading] =
    useState(false)

  const [error, setError] = useState('')

  const refresh = useCallback(async () => {
    try {
      const data = await getExecutions(100)

      setExecutions(data.executions)

    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let active = true

    getExecutions(100)
      .then(data => {
        if (active) {
          setExecutions(data.executions)
        }
      })
      .catch(err => {
        if (active) {
          setError(getErrorMessage(err))
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false)
        }
      })

    return () => {
      active = false
    }
  }, [])

  function handleRefresh() {
    setLoading(true)
    setError('')
    void refresh()
  }

  async function selectExecution(executionId: string) {
    setDetailLoading(true)
    setSelected(null)
    setError('')

    try {
      const trace = await getExecution(executionId)

      setSelected(trace)

    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setDetailLoading(false)
    }
  }

  return (
    <div className="space-y-6">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div>

          <h2 className="text-2xl font-bold">
            Execution History
          </h2>

          <p className="text-slate-400 mt-2">
            Inspect historical routing decisions,
            costs and execution graphs.
          </p>

        </div>

        <button
          type="button"
          disabled={loading}
          onClick={handleRefresh}
          className="flex items-center gap-2 rounded-lg border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800"
        >

          <RefreshCw
            size={16}
            className={loading ? 'animate-spin' : ''}
          />

          Refresh

        </button>

      </div>

      {error && (
        <div role="alert" className="rounded-lg border border-red-900 bg-red-950/30 p-4 text-sm text-red-300">
          {error}
        </div>
      )}

      <section className="panel overflow-x-auto">

        <table className="w-full text-sm text-left">

          <thead className="text-slate-400 border-b border-slate-700">

            <tr>

              {[
                'Execution ID',
                'Model',
                'Route',
                'Status',
                'Latency',
                'Cost',
                'Tokens',
                'Trace',
              ].map(label => (
                <th
                  key={label}
                  className="p-3 font-medium whitespace-nowrap"
                >
                  {label}
                </th>
              ))}

            </tr>

          </thead>

          <tbody>

            {executions.map(item => (
              <tr
                key={item.execution_id}
                className={`border-b border-slate-800 ${
                  selected?.execution_id === item.execution_id
                    ? 'bg-indigo-500/10'
                    : 'hover:bg-slate-800/30'
                }`}
              >

                <td className="p-3">

                  <p className="font-mono text-xs">
                    {item.execution_id.slice(0, 8)}
                  </p>

                  <p className="text-xs text-slate-500 mt-1 whitespace-nowrap">
                    {new Date(item.created_at).toLocaleString()}
                  </p>

                </td>

                <td className="p-3">
                  {item.selected_model ?? '—'}
                </td>

                <td className="p-3">
                  {item.route ?? '—'}
                </td>

                <td
                  className={`p-3 ${
                    item.success
                      ? 'text-emerald-400'
                      : 'text-red-400'
                  }`}
                >
                  {item.status}
                </td>

                <td className="p-3 whitespace-nowrap">
                  {item.latency_ms != null
                    ? `${item.latency_ms.toFixed(2)} ms`
                    : 'Unknown'}
                </td>

                <td className="p-3 whitespace-nowrap">
                  {item.estimated_cost_usd != null
                    ? `$${item.estimated_cost_usd.toFixed(8)}`
                    : 'Unknown'}
                </td>

                <td className="p-3">
                  {item.total_tokens ?? 'Unknown'}
                </td>

                <td className="p-3">

                  <button
                    type="button"
                    disabled={detailLoading}
                    onClick={() => selectExecution(item.execution_id)}
                    className="flex items-center gap-2 text-indigo-300 hover:text-indigo-100"
                  >

                    <Workflow size={16} />

                    View

                  </button>

                </td>

              </tr>
            ))}

            {executions.length === 0 && (
              <tr>

                <td colSpan={8}>

                  <div className="min-h-48 flex flex-col items-center justify-center text-slate-500">

                    <History size={36} />

                    <p className="text-sm mt-4">
                      {loading
                        ? 'Loading execution history...'
                        : 'No executions recorded'}
                    </p>

                  </div>

                </td>

              </tr>
            )}

          </tbody>

        </table>

      </section>

      {detailLoading && (
        <div className="panel text-sm text-slate-400">
          Loading execution trace...
        </div>
      )}

      {selected && (
        <section className="panel space-y-5">

          <div>

            <h3 className="font-semibold">
              Execution Trace
            </h3>

            <p className="text-xs text-slate-500 mt-2 break-all">
              {selected.execution_id}
            </p>

          </div>

          <div className="rounded-lg bg-[#0b1220] border border-slate-800 p-4">

            <p className="text-sm text-slate-400">
              Routing Explanation
            </p>

            <p className="text-sm text-slate-200 mt-2">
              {selected.routing_reason ?? '—'}
            </p>

            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-5 text-sm">

              <div>
                <p className="text-xs text-slate-500">
                  Complexity
                </p>

                {selected.complexity ?? '—'}
              </div>

              <div>
                <p className="text-xs text-slate-500">
                  Risk
                </p>

                {selected.risk_level ?? '—'}
              </div>

              <div>
                <p className="text-xs text-slate-500">
                  Verification
                </p>

                {selected.verification
                  ? selected.verification.passed
                    ? 'PASSED'
                    : 'FAILED'
                  : 'Unavailable'}
              </div>

              <div>
                <p className="text-xs text-slate-500">
                  Diagnostic errors
                </p>

                {selected.error_count}
              </div>

            </div>

          </div>

          <ExecutionGraph
            key={selected.execution_id}
            graph={selected.graph}
            nodeResults={selected.node_results}
          />

        </section>
      )}

    </div>
  )
}