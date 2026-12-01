import { useEffect, useState } from 'react'
import { getModels, getErrorMessage } from '../services/api'
import type { ModelInformation } from '../types/api'

import {
  Activity,
  ShieldCheck,
  Database,
  RefreshCw,
} from 'lucide-react'

const weights = [
  {
    label: 'Answer Quality',
    value: 45,
    color: 'bg-indigo-500',
  },
  {
    label: 'Reliability',
    value: 20,
    color: 'bg-emerald-500',
  },
  {
    label: 'Cost Efficiency',
    value: 20,
    color: 'bg-amber-500',
  },
  {
    label: 'Latency Efficiency',
    value: 15,
    color: 'bg-violet-500',
  },
]

const rules = [
  'Minimum five observations per task and model group.',
  'Rule-based routing during insufficient historical data.',
  'Capability, risk, context and budget constraints preserved.',
  'Primary and escalated model feedback recorded separately.',
  'Historical performance persisted in SQLite.',
]

export default function Optimization() {

  const [models, setModels] =
    useState<ModelInformation[]>([])

  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    getModels()
      .then(data => {
        if (active) setModels(data.models)
      })
      .catch(err => {
        if (active) setError(getErrorMessage(err))
      })

    return () => {
      active = false
    }
  }, [])

  return (
    <div className="space-y-6">

      <div>
        <h2 className="text-2xl font-bold">
          Self-Optimization Policy
        </h2>

        <p className="text-slate-400 mt-2">
          Feedback-driven model selection using historical
          execution performance.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">

        {[
          {
            label: 'Policy',
            value: 'Adaptive',
            icon: Activity,
          },
          {
            label: 'Observation Threshold',
            value: '5',
            icon: Database,
          },
          {
            label: 'Fallback Policy',
            value: 'Rule-based',
            icon: ShieldCheck,
          },
        ].map(({ label, value, icon: Icon }) => (
          <div key={label} className="panel">

            <Icon className="text-indigo-400" size={24} />

            <p className="text-sm text-slate-400 mt-4">
              {label}
            </p>

            <p className="text-2xl font-bold mt-2">
              {value}
            </p>

          </div>
        ))}

      </div>

      <section className="panel space-y-6">

        <h3 className="font-semibold">
          Optimization Score
        </h3>

        <div className="rounded-lg bg-[#0b1220] border border-slate-800 p-5 text-center font-mono text-indigo-300">
          S = 0.45Q + 0.20R + 0.20C + 0.15L
        </div>

        {weights.map(weight => (
          <div key={weight.label}>

            <div className="flex justify-between text-sm mb-2">

              <span>{weight.label}</span>

              <span className="text-slate-400">
                {weight.value}%
              </span>

            </div>

            <div className="h-2.5 bg-slate-800 rounded-full overflow-hidden">

              <div
                className={`${weight.color} h-full rounded-full`}
                style={{ width: `${weight.value}%` }}
              />

            </div>

          </div>
        ))}

      </section>

      <section className="panel">

        <h3 className="font-semibold mb-5">
          Optimization Rules
        </h3>

        <div className="space-y-4">

          {rules.map(rule => (
            <div
              key={rule}
              className="flex items-start gap-3 text-sm text-slate-300"
            >
              <ShieldCheck
                size={18}
                className="text-emerald-400 shrink-0"
              />

              {rule}

            </div>
          ))}

        </div>

      </section>

      <section className="panel space-y-4">

        <h3 className="font-semibold">
          Configured Model Registry
        </h3>

        {error && (
          <p className="text-sm text-red-400">
            {error}
          </p>
        )}

        {!error && models.length === 0 && (
          <p className="text-sm text-slate-500">
            No model information available.
          </p>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">

          {models.map(model => (
            <div
              key={model.model_id}
              className="rounded-lg border border-slate-800 bg-[#0b1220] p-4"
            >

              <div className="flex items-center justify-between gap-3">

                <p className="font-semibold text-sm break-all">
                  {model.display_name}
                </p>

                <span className={model.enabled ? 'text-xs text-emerald-400' : 'text-xs text-slate-500'}>
                  {model.enabled ? 'Enabled' : 'Disabled'}
                </span>

              </div>

              <p className="text-xs text-slate-400 mt-2 break-all">
                {model.model_id}
              </p>

              <p className="text-xs text-indigo-300 mt-3">
                {model.model_tier} · {model.provider}
              </p>

              <div className="flex flex-wrap gap-2 mt-3">

                {model.capabilities.map(capability => (
                  <span
                    key={capability}
                    className="text-xs px-2 py-1 rounded bg-slate-800 text-slate-300"
                  >
                    {capability}
                  </span>
                ))}

              </div>

            </div>
          ))}

        </div>

      </section>

      <section className="panel flex items-center gap-4">

        <RefreshCw size={25} className="text-indigo-400" />

        <div>
          <h3 className="font-semibold">
            Continuous Feedback
          </h3>

          <p className="text-sm text-slate-400 mt-1">
            Completed inference stages contribute observations
            for future routing decisions.
          </p>
        </div>

      </section>

    </div>
  )
}