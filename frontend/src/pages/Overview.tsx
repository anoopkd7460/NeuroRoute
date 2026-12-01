import { useCallback, useEffect, useState } from 'react'

import {
  Activity,
  CheckCircle2,
  Timer,
  Wallet,
  Database,
  ArrowUpRight,
  RefreshCw,
} from 'lucide-react'

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  PieChart,
  Pie,
  Cell,
} from 'recharts'

import MetricCard from '../components/metrics/MetricCard'

import {
  getMetricsSummary,
  getExecutions,
  getErrorMessage,
} from '../services/api'

import type {
  MetricsSummary,
  ExecutionRecord,
} from '../types'

const COLORS = [
  '#818cf8',
  '#34d399',
  '#f59e0b',
  '#38bdf8',
  '#a78bfa',
]

export default function Overview() {
  const [summary, setSummary] =
    useState<MetricsSummary | null>(null)

  const [executions, setExecutions] =
    useState<ExecutionRecord[]>([])

  const [loading, setLoading] = useState(true)

  const [error, setError] = useState('')

  const refresh = useCallback(async () => {
    try {
      const [metrics, history] = await Promise.all([
        getMetricsSummary(),
        getExecutions(20),
      ])

      setSummary(metrics)
      setExecutions(history.executions)

    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let active = true

    Promise.all([
      getMetricsSummary(),
      getExecutions(20),
    ])
      .then(([metrics, history]) => {
        if (!active) return

        setSummary(metrics)
        setExecutions(history.executions)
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

  const metrics = [
    {
      title: 'Total Executions',
      value: summary?.total_executions ?? '—',
      description: 'Recorded inference workflows',
      icon: Activity,
    },
    {
      title: 'Success Rate',
      value: summary && summary.total_executions > 0
        ? `${(summary.success_rate * 100).toFixed(2)}%`
        : '—',
      description: 'Successful workflow percentage',
      icon: CheckCircle2,
    },
    {
      title: 'Average Latency',
      value: summary?.average_latency_ms != null
        ? `${(summary.average_latency_ms / 1000).toFixed(2)} s`
        : '—',
      description: 'End-to-end execution time',
      icon: Timer,
    },
    {
      title: 'Estimated Cost',
      value: summary
        ? `$${summary.total_estimated_cost_usd.toFixed(6)}`
        : '—',
      description: summary
        ? `${summary.unknown_cost_executions} executions with unknown cost`
        : 'Known inference expenditure',
      icon: Wallet,
    },
    {
      title: 'Token Consumption',
      value: summary?.total_known_tokens.toLocaleString()
        ?? '—',
      description: summary
        ? `${summary.unknown_token_executions} executions with unknown usage`
        : 'Known input and output tokens',
      icon: Database,
    },
    {
      title: 'Escalations',
      value: summary?.total_escalations ?? '—',
      description: 'Strong model recovery attempts',
      icon: ArrowUpRight,
    },
  ]

  const chartData = [...executions]
    .reverse()
    .map((item, index) => ({
      name: `Run ${index + 1}`,
      latency: item.latency_ms,
    }))

  const modelData = (
    summary?.model_distribution ?? []
  ).map(item => ({
    name: item.selected_model ?? 'Unknown',
    value: item.count,
  }))

  return (
    <div className="space-y-6">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div>
          <h2 className="text-2xl font-bold">
            Inference Intelligence
          </h2>

          <p className="text-slate-400 mt-2">
            Monitor actual routing decisions,
            execution performance and resource efficiency.
          </p>
        </div>

        <button
          type="button"
          onClick={handleRefresh}
          disabled={loading}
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

      {loading && !summary && (
        <p className="text-sm text-slate-400">
          Loading execution metrics...
        </p>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">

        {metrics.map(metric => (
          <MetricCard
            key={metric.title}
            {...metric}
          />
        ))}

      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">

        <section className="panel min-w-0">

          <h3 className="font-semibold mb-5">
            Execution Latency
          </h3>

          {chartData.length > 0 ? (
            <div className="h-72 w-full">

              <ResponsiveContainer width="100%" height="100%">

                <BarChart data={chartData}>

                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#243047"
                  />

                  <XAxis
                    dataKey="name"
                    stroke="#94a3b8"
                    fontSize={11}
                  />

                  <YAxis
                    stroke="#94a3b8"
                    fontSize={11}
                    unit=" ms"
                  />

                  <Tooltip
                    contentStyle={{
                      background: '#111a2b',
                      border: '1px solid #334155',
                      borderRadius: 8,
                    }}
                  />

                  <Bar
                    dataKey="latency"
                    name="Latency (ms)"
                    fill="#818cf8"
                    radius={[5, 5, 0, 0]}
                  />

                </BarChart>

              </ResponsiveContainer>

            </div>
          ) : (
            <div className="h-72 flex items-center justify-center text-sm text-slate-500">
              No execution data available
            </div>
          )}

        </section>

        <section className="panel min-w-0">

          <h3 className="font-semibold mb-5">
            Model Distribution
          </h3>

          {modelData.length > 0 ? (
            <>

              <div className="h-56 w-full">

                <ResponsiveContainer width="100%" height="100%">

                  <PieChart>

                    <Pie
                      data={modelData}
                      dataKey="value"
                      nameKey="name"
                      innerRadius={60}
                      outerRadius={90}
                      paddingAngle={3}
                      stroke="none"
                    >

                      {modelData.map((item, index) => (
                        <Cell
                          key={item.name}
                          fill={COLORS[index % COLORS.length]}
                        />
                      ))}

                    </Pie>

                    <Tooltip
                      contentStyle={{
                        background: '#111a2b',
                        border: '1px solid #334155',
                      }}
                    />

                  </PieChart>

                </ResponsiveContainer>

              </div>

              <div className="space-y-2">

                {modelData.map((item, index) => (
                  <div
                    key={item.name}
                    className="flex items-center justify-between gap-3 text-xs"
                  >

                    <div className="flex items-center gap-2">

                      <span
                        className="w-3 h-3 rounded-full shrink-0"
                        style={{
                          background:
                            COLORS[index % COLORS.length],
                        }}
                      />

                      <span className="break-all text-slate-300">
                        {item.name}
                      </span>

                    </div>

                    <span>{item.value}</span>

                  </div>
                ))}

              </div>

            </>
          ) : (
            <div className="h-72 flex items-center justify-center text-sm text-slate-500">
              No model usage recorded
            </div>
          )}

        </section>

      </div>

      <section className="panel overflow-x-auto">

        <h3 className="font-semibold mb-5">
          Recent Executions
        </h3>

        <table className="w-full text-sm text-left">

          <thead className="text-slate-400 border-b border-slate-700">

            <tr>

              {['Execution', 'Model', 'Route', 'Status', 'Latency'].map(label => (
                <th key={label} className="p-3 font-medium">
                  {label}
                </th>
              ))}

            </tr>

          </thead>

          <tbody>

            {executions.slice(0, 5).map(item => (
              <tr
                key={item.execution_id}
                className="border-b border-slate-800"
              >

                <td className="p-3 font-mono text-xs">
                  {item.execution_id.slice(0, 8)}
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

              </tr>
            ))}

            {executions.length === 0 && (
              <tr>
                <td
                  colSpan={5}
                  className="p-10 text-center text-slate-500"
                >
                  No recorded executions
                </td>
              </tr>
            )}

          </tbody>

        </table>

      </section>

    </div>
  )
}