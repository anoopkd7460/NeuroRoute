interface ResourceMetersProps {
  costUsed?: number | null
  costLimit?: number | null
  latencyMs?: number | null
  latencyLimit?: number | null
  costUncertain?: boolean
}

export default function ResourceMeters({
  costUsed,
  costLimit,
  latencyMs,
  latencyLimit,
  costUncertain,
}: ResourceMetersProps) {
  const resources = [
    {
      label: 'Accounted cost',
      used: costUsed,
      limit: costLimit,
      format: (value: number) =>
        `$${value.toFixed(6)}`,
    },
    {
      label: 'Execution time',
      used: latencyMs != null
        ? latencyMs / 1000
        : null,
      limit: latencyLimit,
      format: (value: number) =>
        `${value.toFixed(3)}s`,
    },
  ]

  return (
    <section className="nr-resource-meters">
      <h4>Resource utilization</h4>

      {resources.map(resource => {
        const { used, limit } = resource

        const known =
          used != null &&
          limit != null &&
          limit > 0

        const percentage = known
          ? used / limit * 100
          : null

        return (
          <div key={resource.label}>
            <div className="nr-resource-label">
              <span>{resource.label}</span>

              <strong>
                {percentage != null
                  ? `${percentage.toFixed(2)}%`
                  : 'Unavailable'}
              </strong>
            </div>

            <div
              className="nr-resource-track"
              role="meter"
              aria-label={resource.label}
              aria-valuemin={percentage != null ? 0 : undefined}
              aria-valuemax={percentage != null ? 100 : undefined}
              aria-valuenow={
                percentage != null
                  ? Math.min(100, Math.max(0, percentage))
                  : undefined
              }
              aria-valuetext={
                percentage != null
                  ? `${percentage.toFixed(2)} percent`
                  : 'Unavailable'
              }
            >
              <div
                style={{
                  width: `${
                    Math.min(
                      100,
                      Math.max(0, percentage ?? 0),
                    )
                  }%`,
                  background:
                    percentage != null && percentage > 100
                      ? 'var(--nr-danger)'
                      : 'var(--nr-iris)',
                }}
              />
            </div>

            <div className="nr-resource-caption">
              <span>
                Used: {used != null
                  ? resource.format(used)
                  : 'Unknown'}
              </span>

              <span>
                Limit: {limit != null
                  ? resource.format(limit)
                  : 'Unknown'}
              </span>
            </div>
          </div>
        )
      })}

      {costUncertain && (
        <p className="text-xs text-amber-700">
          Some provider usage is uncertain.
          Accounted cost may include reserved estimates.
        </p>
      )}
    </section>
  )
}