import { useEffect, useState } from 'react'
import { getModels, getErrorMessage } from '../services/api'
import type { ModelInformation } from '../types/api'
import OptimizationOrbit from '../components/metrics/OptimizationOrbit'

import {
  Activity,
  ShieldCheck,
  Database,
  RefreshCw,
} from 'lucide-react'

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
    <div className="nr-model-intelligence space-y-8">

      <div>
        <h2 className="nr-page-title">
          Built to adapt.
        </h2>

        <p className="text-slate-600 mt-2">
          Feedback-driven model selection using historical
          execution performance.
        </p>
      </div>

      <div className="nr-policy-strip">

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

            <Icon className="text-indigo-600" size={24} />

            <p className="text-sm text-slate-600 mt-4">
              {label}
            </p>

            <p className="text-2xl font-bold mt-2">
              {value}
            </p>

          </div>
        ))}

      </div>

      <section className="panel nr-optimization-surface">
        <div className="nr-section-kicker">
          <span>ADAPTIVE POLICY / 01</span>
          <span>DEFAULT CONFIGURATION</span>
        </div>

        <h3 className="nr-panel-heading">
          The balance of intelligence.
        </h3>

        <OptimizationOrbit />
      </section>

      <section className="panel">

        <h3 className="font-semibold mb-5">
          Optimization Rules
        </h3>

        <div className="space-y-4">

          {rules.map(rule => (
            <div
              key={rule}
              className="flex items-start gap-3 text-sm text-slate-700"
            >
              <ShieldCheck
                size={18}
                className="text-emerald-700 shrink-0"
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
          <p className="text-sm text-red-600">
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
              className="nr-model-profile"
            >

              <div className="flex items-center justify-between gap-3">

                <p className="font-semibold text-sm break-all">
                  {model.display_name}
                </p>

                <span className={model.enabled ? 'text-xs text-emerald-700' : 'text-xs text-slate-500'}>
                  {model.enabled ? 'Enabled' : 'Disabled'}
                </span>

              </div>

              <p className="text-xs text-slate-600 mt-2 break-all">
                {model.model_id}
              </p>

              <p className="text-xs text-indigo-700 mt-3">
                {model.model_tier} · {model.provider}
              </p>

              <div className="flex flex-wrap gap-2 mt-3">

                {model.capabilities.map(capability => (
                  <span
                    key={capability}
                    className="text-xs px-2 py-1 rounded bg-slate-200 text-slate-700"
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

        <RefreshCw size={25} className="text-indigo-600" />

        <div>
          <h3 className="font-semibold">
            Continuous Feedback
          </h3>

          <p className="text-sm text-slate-600 mt-1">
            Completed inference stages contribute observations
            for future routing decisions.
          </p>
        </div>

      </section>

    </div>
  )
}