import { Cpu } from 'lucide-react'
import { useLocation } from 'react-router-dom'

const pageTitles: Record<string, string> = {
  '/': 'System Overview',
  '/inference': 'Inference Workspace',
  '/executions': 'Execution History',
  '/optimization': 'Optimization Policy',
}

export default function Header() {
  const location = useLocation()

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

      <div className="flex items-center gap-2 text-sm text-slate-400">

        <Cpu size={18} className="text-indigo-400" />

        <span className="hidden sm:inline">
          Adaptive Inference Engine
        </span>

      </div>

    </header>
  )
}