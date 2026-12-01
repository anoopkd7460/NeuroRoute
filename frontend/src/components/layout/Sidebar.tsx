import { NavLink } from 'react-router-dom'

import {
  Activity,
  BrainCircuit,
  History,
  LayoutDashboard,
  Workflow,
} from 'lucide-react'

const navigation = [
  {
    label: 'Overview',
    path: '/',
    icon: LayoutDashboard,
  },
  {
    label: 'Inference',
    path: '/inference',
    icon: BrainCircuit,
  },
  {
    label: 'Executions',
    path: '/executions',
    icon: History,
  },
  {
    label: 'Optimization',
    path: '/optimization',
    icon: Activity,
  },
]

export default function Sidebar() {
  return (
    <aside className="w-full md:w-64 md:min-h-screen shrink-0 border-r border-slate-800 bg-[#0b1220] p-5 flex flex-col">

      <div className="flex items-center gap-3 mb-10">
        <div className="rounded-xl bg-indigo-500/15 p-3">
          <Workflow size={26} className="text-indigo-400" />
        </div>

        <div>
          <h1 className="text-xl font-bold">
            NeuroRoute
          </h1>

          <p className="text-xs text-slate-400">
            Adaptive AI Engine
          </p>
        </div>
      </div>

      <p className="text-xs uppercase tracking-widest text-slate-500 mb-4">
        Workspace
      </p>

      <nav className="flex md:flex-col flex-wrap gap-2">
        {navigation.map(({ label, path, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            end={path === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium ${
                isActive
                  ? 'bg-indigo-500/15 text-indigo-300'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-white'
              }`
            }
          >
            <Icon size={19} />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="mt-auto pt-10">
        <div className="border-t border-slate-800 pt-5">
          <p className="text-sm font-semibold">
            NeuroRoute v1.0
          </p>

          <p className="text-xs text-slate-500 mt-1">
            Self-Optimizing Inference
          </p>

          <p className="text-xs text-slate-500 mt-1">
            SpectoV SNH'26
          </p>
        </div>
      </div>

    </aside>
  )
}