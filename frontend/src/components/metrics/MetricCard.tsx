import type { LucideIcon } from 'lucide-react'

interface MetricCardProps {
  title: string
  value: string | number
  description: string
  icon: LucideIcon
}

export default function MetricCard({
  title,
  value,
  description,
  icon: Icon,
}: MetricCardProps) {
  return (
    <div className="panel">

      <div className="flex items-center justify-between gap-3">

        <p className="text-sm text-slate-400">
          {title}
        </p>

        <div className="p-2 rounded-lg bg-indigo-500/10">
          <Icon size={19} className="text-indigo-400" />
        </div>

      </div>

      <p className="text-3xl font-bold mt-4">
        {value}
      </p>

      <p className="text-xs text-slate-500 mt-3">
        {description}
      </p>

    </div>
  )
}