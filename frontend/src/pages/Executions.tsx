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

  const [search, setSearch] = useState('')

  const [statusFilter, setStatusFilter] =
    useState('ALL')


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

  const filteredExecutions = executions.filter(item => {
    const query = search.trim().toLowerCase()

    const searchable = [
      item.execution_id,
      item.selected_model ?? '',
      item.route ?? '',
      item.status,
    ].join(' ').toLowerCase()

    const matchesSearch = searchable.includes(query)

    const matchesStatus =
      statusFilter === 'ALL' ||
      (statusFilter === 'SUCCESS' && item.success) ||
      (statusFilter === 'FAILED' && !item.success)

    return matchesSearch && matchesStatus
  })

  return (
    <div className="nr-history space-y-8">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div>

          <h2 className="nr-page-title">
            Every decision, recorded.
          </h2>

          <p className="text-slate-600 mt-2">
            Inspect historical routing decisions,
            costs and execution graphs.
          </p>

        </div>

        <button
          type="button"
          disabled={loading}
          onClick={handleRefresh}
          className="nr-action-button"
        >

          <RefreshCw
            size={16}
            className={loading ? 'animate-spin' : ''}
          />

          Refresh

        </button>

      </div>

      {error && (
        <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="nr-history-toolbar">
        <div className="nr-search-wrap">
          <input
            type="search"
            className="field"
            aria-label="Search executions"
            placeholder="Search ID, model or route..."
            value={search}
            onChange={event => setSearch(event.target.value)}
          />
        </div>

        <select
          className="field nr-status-filter"
          aria-label="Filter execution status"
          value={statusFilter}
          onChange={event =>
            setStatusFilter(event.target.value)
          }
        >
          <option value="ALL">All statuses</option>
          <option value="SUCCESS">Successful</option>
          <option value="FAILED">Unsuccessful</option>
        </select>

        <span className="nr-history-count">
          {filteredExecutions.length} / {executions.length} records
        </span>
      </div>

      <section className="panel nr-history-table overflow-x-auto">

        <table className="w-full text-sm text-left">

          <thead className="text-slate-600 border-b border-slate-200">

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

            {filteredExecutions.map(item => (
              <tr
                key={item.execution_id}
                className={`border-b border-slate-200 ${
                  selected?.execution_id === item.execution_id
                    ? 'bg-indigo-500/10'
                    : 'hover:bg-slate-100'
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
                      ? 'text-emerald-700'
                      : 'text-red-600'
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
                    className="nr-trace-button"
                  >

                    <Workflow size={16} />

                    View

                  </button>

                </td>

              </tr>
            ))}

            {filteredExecutions.length === 0 && (
              <tr>

                <td colSpan={8}>

                  <div className="min-h-48 flex flex-col items-center justify-center text-slate-500">

                    <History size={36} />

                    <p className="text-sm mt-4">
                      {loading
                        ? 'Loading execution history...'
                        : executions.length === 0
                          ? 'No executions recorded'
                          : 'No matching executions'}
                    </p>

                  </div>

                </td>

              </tr>
            )}

          </tbody>

        </table>

      </section>

      {detailLoading && (
        <div className="panel text-sm text-slate-600">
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

          <div className="rounded-lg bg-[#f8f8fc] border border-slate-200 p-4">

            <p className="text-sm text-slate-600">
              Routing Explanation
            </p>

            <p className="text-sm text-slate-800 mt-2">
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