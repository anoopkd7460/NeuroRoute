import { useEffect, useState } from 'react'

import {
  BrainCircuit,
  FileText,
  Network,
  ShieldCheck,
  Zap,
} from 'lucide-react'

interface IdleCanvasProps {
  loading: boolean
}

export default function IdleCanvas({
  loading,
}: IdleCanvasProps) {
  const [startedAt] = useState(() => Date.now())

  const [elapsed, setElapsed] = useState(0)

  useEffect(() => {
    if (!loading) return

    const interval = window.setInterval(() => {
      setElapsed((Date.now() - startedAt) / 1000)
    }, 100)

    return () => window.clearInterval(interval)
  }, [loading, startedAt])

  return (
    <div className="nr-idle-canvas">
      <div className="nr-idle-top">
        <span>FIG. 02 / EXECUTION ARCHITECTURE</span>

        <span>
          {loading ? 'REQUEST IN PROGRESS' : 'STANDBY'}
        </span>
      </div>

      <div className="nr-idle-network">
        <svg
          viewBox="0 0 900 350"
          className="nr-idle-lines"
          aria-hidden="true"
        >
          <path d="M80 175 C220 175 240 175 450 175" />
          <path d="M450 175 C600 175 620 55 820 55" />
          <path d="M450 175 H820" />
          <path d="M450 175 C600 175 620 295 820 295" />

          <ellipse
            cx="450"
            cy="175"
            rx="190"
            ry="130"
            className="nr-idle-orbit"
          />

          <ellipse
            cx="450"
            cy="175"
            rx="135"
            ry="95"
            className="nr-idle-orbit"
          />
        </svg>

        <div className="nr-idle-input nr-idle-node">
          <Network size={20} />
          <span>Request</span>
        </div>

        <div
          className={`nr-idle-core ${
            loading ? 'is-processing' : ''
          }`}
        >
          <div className="nr-idle-core-ring" />

          <div className="nr-idle-core-ring nr-ring-outer" />

          <div className="nr-idle-core-icon">
            <BrainCircuit size={42} strokeWidth={1.3} />
          </div>

          <span>ADAPTIVE CORE</span>
        </div>

        <div className="nr-idle-fast nr-idle-node">
          <Zap size={20} />
          <span>FAST</span>
        </div>

        <div className="nr-idle-strong nr-idle-node">
          <BrainCircuit size={20} />
          <span>STRONG</span>
        </div>

        <div className="nr-idle-rag nr-idle-node">
          <FileText size={20} />
          <span>HYBRID RAG</span>
        </div>
      </div>

      <div className="nr-idle-bottom" role="status">
        {loading ? (
          <>
            <span className="nr-processing-dot" />

            Processing request · {elapsed.toFixed(1)}s
          </>
        ) : (
          <>
            <ShieldCheck size={16} />

            Submit a request to reveal its actual execution path.
          </>
        )}
      </div>

      <span className="nr-idle-disclaimer">
        Architecture illustration — not live node status
      </span>
    </div>
  )
}