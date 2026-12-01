import { useEffect, useState } from 'react'

import { Cpu } from 'lucide-react'

import { useLocation } from 'react-router-dom'

import { getHealth } from '../../services/api'

const pageTitles: Record<string, string> = {
  '/': 'System Overview',
  '/inference': 'Inference Workspace',
  '/executions': 'Execution History',
  '/optimization': 'Optimization Policy',
}

type HealthStatus =
  | 'checking'
  | 'online'
  | 'offline'

export default function Header() {
  const location = useLocation()

  const [status, setStatus] =
    useState<HealthStatus>('checking')

  useEffect(() => {
    let active = true

    async function checkHealth() {
      try {
        const response = await getHealth()

        if (active) {
          setStatus(
            response.status === 'healthy'
              ? 'online'
              : 'offline',
          )
        }

      } catch {
        if (active) {
          setStatus('offline')
        }
      }
    }

    void checkHealth()

    const interval = window.setInterval(
      checkHealth,
      30000,
    )

    return () => {
      active = false
      window.clearInterval(interval)
    }
  }, [])

  return (
    <header className="flex items-center justify-between gap-4 border-b border-slate-800 px-5 md:px-8 py-5">

      <div>

        <h2 className="text-xl font-semibold">
          {pageTitles[location.pathname] || 'NeuroRoute'}
        </h2>

        <p className="text-sm text-slate-400 mt-1">
          Intelligent routing. Efficient inference.
        </p>

      </div>

      <div className="flex flex-wrap items-center justify-end gap-4">

        <div className="hidden lg:flex items-center gap-2 text-sm text-slate-400">

          <Cpu size={18} className="text-indigo-400" />

          Adaptive Inference Engine

        </div>

        <div className="flex items-center gap-2 text-xs">

          <span
            className={`w-2.5 h-2.5 rounded-full ${
              status === 'online'
                ? 'bg-emerald-400'
                : status === 'offline'
                  ? 'bg-red-400'
                  : 'bg-amber-400'
            }`}
          />

          <span
            className={
              status === 'online'
                ? 'text-emerald-400'
                : status === 'offline'
                  ? 'text-red-400'
                  : 'text-amber-400'
            }
          >
            {status === 'online'
              ? 'Backend Online'
              : status === 'offline'
                ? 'Backend Offline'
                : 'Connecting...'}
          </span>

        </div>

      </div>

    </header>
  )
}