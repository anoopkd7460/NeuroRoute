const weights = [
  {
    label: 'Answer quality',
    value: 45,
    offset: 0,
    color: '#6556ea',
  },
  {
    label: 'Reliability',
    value: 20,
    offset: 45,
    color: '#16856a',
  },
  {
    label: 'Cost efficiency',
    value: 20,
    offset: 65,
    color: '#d99b50',
  },
  {
    label: 'Latency efficiency',
    value: 15,
    offset: 85,
    color: '#a99df5',
  },
]

const circumference = 2 * Math.PI * 105

export default function OptimizationOrbit() {
  return (
    <div className="nr-optimization-orbit">
      <div className="nr-orbit-visual">
        <svg
          viewBox="0 0 340 340"
          role="img"
          aria-label="Optimization weights: quality 45%, reliability 20%, cost 20%, latency 15%"
        >
          <circle
            cx="170"
            cy="170"
            r="140"
            fill="none"
            stroke="#dedcec"
            strokeDasharray="3 7"
          />

          {weights.map(weight => {
            const length =
              circumference * weight.value / 100 - 7

            return (
              <circle
                key={weight.label}
                cx="170"
                cy="170"
                r="105"
                fill="none"
                stroke={weight.color}
                strokeWidth="27"
                strokeDasharray={
                  `${length} ${circumference - length}`
                }
                strokeDashoffset={
                  -circumference * weight.offset / 100
                }
                transform="rotate(-90 170 170)"
                className="nr-weight-segment"
              >
                <title>
                  {weight.label}: {weight.value}%
                </title>
              </circle>
            )
          })}

          <circle
            cx="170"
            cy="170"
            r="72"
            fill="white"
            stroke="#e0e2ec"
          />

          <text
            x="170"
            y="165"
            textAnchor="middle"
            fontSize="28"
            fontWeight="600"
            fill="#171a2c"
            fontFamily="Space Grotesk"
          >
            Adaptive
          </text>

          <text
            x="170"
            y="186"
            textAnchor="middle"
            fontSize="9"
            letterSpacing="1"
            fill="#6556ea"
            fontFamily="JetBrains Mono"
          >
            OPTIMIZATION CORE
          </text>
        </svg>
      </div>

      <div className="nr-orbit-legend">
        {weights.map(weight => (
          <div
            key={weight.label}
            className="nr-orbit-legend-item"
          >
            <span
              className="nr-orbit-legend-dot"
              style={{
                backgroundColor: weight.color,
              }}
            />

            <span>{weight.label}</span>

            <strong>{weight.value}%</strong>
          </div>
        ))}

        <div className="nr-optimization-formula">
          S = 0.45Q + 0.20R + 0.20C + 0.15L
        </div>

        <p>
          Default policy weights. Historical observations
          inform routing when sufficient evidence exists.
        </p>
      </div>
    </div>
  )
}