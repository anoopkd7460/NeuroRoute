import { useRef } from 'react'
import type { PointerEvent } from 'react'

const threads = Array.from({ length: 36 }, (_, index) => {
  const y = 40 + index * 12
  const offset = (index - 17.5) * 3

  return {
    id: index,
    path: `
      M -40 ${y}
      C 180 ${y},
        270 ${250 + offset},
        450 250
      S 710 ${y},
        940 ${y}
    `,
    prominent: index % 5 === 0,
  }
})

const orbitParticles = Array.from(
  { length: 28 },
  (_, index) => {
    const angle = index * 2.399963
    const radius = 38 + index * 5.2

    return {
      x: 450 + Math.cos(angle) * radius,
      y: 250 + Math.sin(angle) * radius * 0.68,
      size: index % 4 === 0 ? 3.6 : 1.8,
    }
  },
)

export default function NeuralField() {
  const fieldRef = useRef<HTMLDivElement>(null)

  function handlePointerMove(
    event: PointerEvent<HTMLDivElement>,
  ) {
    const element = fieldRef.current

    if (!element) return

    const bounds = element.getBoundingClientRect()

    const x =
      ((event.clientX - bounds.left) / bounds.width - 0.5) *
      14

    const y =
      ((event.clientY - bounds.top) / bounds.height - 0.5) *
      14

    element.style.setProperty('--field-x', `${x}px`)
    element.style.setProperty('--field-y', `${y}px`)
  }

  function resetPointer() {
    fieldRef.current?.style.setProperty('--field-x', '0px')
    fieldRef.current?.style.setProperty('--field-y', '0px')
  }

  return (
    <div
      className="nr-neural-field"
      ref={fieldRef}
      onPointerMove={handlePointerMove}
      onPointerLeave={resetPointer}
      aria-label="Illustration of adaptive inference routing"
    >
      <svg
        viewBox="0 0 900 500"
        className="nr-neural-svg"
        aria-hidden="true"
      >
        <defs>
          <radialGradient id="nr-core-glow">
            <stop
              offset="0%"
              stopColor="#6556EA"
              stopOpacity=".18"
            />
            <stop
              offset="100%"
              stopColor="#6556EA"
              stopOpacity="0"
            />
          </radialGradient>

          <linearGradient id="nr-thread-gradient">
            <stop
              offset="0%"
              stopColor="#A99DF5"
              stopOpacity=".1"
            />
            <stop
              offset="45%"
              stopColor="#6556EA"
            />
            <stop
              offset="100%"
              stopColor="#69B6CB"
              stopOpacity=".35"
            />
          </linearGradient>

          <filter id="nr-particle-glow">
            <feGaussianBlur
              stdDeviation="2.8"
              result="blur"
            />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>

        <ellipse
          cx="450"
          cy="250"
          rx="330"
          ry="230"
          fill="url(#nr-core-glow)"
        />

        <g className="nr-field-orbits">
          {Array.from({ length: 15 }, (_, index) => (
            <ellipse
              key={index}
              cx="450"
              cy="250"
              rx={42 + index * 12}
              ry={28 + index * 8}
              transform={`rotate(${index * 13} 450 250)`}
              stroke="#A99DF5"
              strokeWidth=".8"
              strokeOpacity=".35"
              fill="none"
            />
          ))}
        </g>

        {threads.map((thread) => (
          <path
            key={thread.id}
            id={`nr-thread-${thread.id}`}
            d={thread.path}
            fill="none"
            stroke="url(#nr-thread-gradient)"
            strokeWidth={thread.prominent ? 1.8 : 0.7}
            opacity={thread.prominent ? 0.8 : 0.28}
          />
        ))}

        {threads
          .filter((thread) => thread.prominent)
          .map((thread, index) => (
            <circle
              key={thread.id}
              r="3.5"
              fill={index % 2 === 0 ? '#6556EA' : '#69B6CB'}
              filter="url(#nr-particle-glow)"
              className="nr-moving-particle"
            >
              <animateMotion
                dur={`${4.5 + index * 0.65}s`}
                begin={`${-index * 1.2}s`}
                repeatCount="indefinite"
              >
                <mpath href={`#nr-thread-${thread.id}`} />
              </animateMotion>
            </circle>
          ))}

        {orbitParticles.map((particle, index) => (
          <circle
            key={index}
            cx={particle.x}
            cy={particle.y}
            r={particle.size}
            fill={index % 3 === 0 ? '#69B6CB' : '#6556EA'}
            opacity=".65"
          />
        ))}

        <circle
          cx="450"
          cy="250"
          r="44"
          fill="white"
          stroke="#D6CFF9"
          strokeWidth="1"
        />

        <circle
          cx="450"
          cy="250"
          r="26"
          fill="#E8E5F8"
          className="nr-core-pulse"
        />

        <circle
          cx="450"
          cy="250"
          r="15"
          fill="#6556EA"
        />

        <circle
          cx="450"
          cy="250"
          r="5"
          fill="#FFFFFF"
        />
      </svg>

      <div className="nr-field-label nr-field-input">
        <span className="nr-field-dot" />
        REQUEST
      </div>

      <div className="nr-field-label nr-field-output">
        <span className="nr-field-dot nr-field-dot-cyan" />
        RESPONSE
      </div>

      <div className="nr-field-caption">
        ADAPTIVE INFERENCE CORE
      </div>

      <div className="nr-field-coordinate">
        NR / ARCHITECTURE.01
      </div>
    </div>
  )
}