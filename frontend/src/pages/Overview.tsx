import {
  Activity,
  CheckCircle2,
  Timer,
  Wallet,
  Database,
  ArrowUpRight,
  BarChart3,
  History,
} from 'lucide-react'

import MetricCard from '../components/metrics/MetricCard'

const metrics = [
  {
    title: 'Total Executions',
    description: 'Recorded inference workflows',
    icon: Activity,
  },
  {
    title: 'Success Rate',
    description: 'Successful workflow percentage',
    icon: CheckCircle2,
  },
  {
    title: 'Average Latency',
    description: 'End-to-end execution time',
    icon: Timer,
  },
  {
    title: 'Estimated Cost',
    description: 'Known inference expenditure',
    icon: Wallet,
  },
  {
    title: 'Token Consumption',
    description: 'Known input and output tokens',
    icon: Database,
  },
  {
    title: 'Escalations',
    description: 'Strong model recovery attempts',
    icon: ArrowUpRight,
  },
]

export default function Overview() {
  return (
    <div className="space-y-6">

      <div>
        <h2 className="text-2xl font-bold">
          Inference Intelligence
        </h2>

        <p className="text-slate-400 mt-2">
          Monitor routing decisions, execution performance,
          and resource efficiency.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
        {metrics.map(metric => (
          <MetricCard
            key={metric.title}
            {...metric}
            value="—"
          />
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">

        {['Execution Performance', 'Model Distribution'].map(title => (
          <section key={title} className="panel">

            <h3 className="font-semibold">
              {title}
            </h3>

            <div className="min-h-52 flex flex-col items-center justify-center text-slate-500">

              <BarChart3 size={36} />

              <p className="text-sm mt-4">
                Awaiting connected execution data
              </p>

            </div>

          </section>
        ))}

      </div>

      <section className="panel">

        <h3 className="font-semibold">
          Recent Executions
        </h3>

        <div className="min-h-40 flex flex-col items-center justify-center text-slate-500">

          <History size={32} />

          <p className="text-sm mt-4">
            Execution history will appear here.
          </p>

        </div>

      </section>

    </div>
  )
}