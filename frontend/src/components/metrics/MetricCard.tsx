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
    <article className="nr-editorial-metric">
      <div className="nr-editorial-metric-top">
        <span>{title}</span>

        <Icon size={20} strokeWidth={1.5} />
      </div>

      <strong>{value}</strong>

      <p>{description}</p>
    </article>
  )
}