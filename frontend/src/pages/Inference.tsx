import { useState } from 'react'

import {
  MessageSquare,
  FileText,
  Image,
  Mic,
  Send,
  Workflow,
  BrainCircuit,
} from 'lucide-react'

import type { Modality } from '../types'

const modalities = [
  {
    id: 'TEXT' as const,
    label: 'Text',
    icon: MessageSquare,
  },
  {
    id: 'DOCUMENT' as const,
    label: 'Document',
    icon: FileText,
  },
  {
    id: 'IMAGE' as const,
    label: 'Image',
    icon: Image,
  },
  {
    id: 'AUDIO' as const,
    label: 'Audio',
    icon: Mic,
  },
]

const examples = [
  'What is machine learning?',
  'Compare supervised and unsupervised learning.',
  'Design a scalable distributed architecture.',
]

export default function Inference() {

  const [modality, setModality] =
    useState<Modality>('TEXT')

  const [prompt, setPrompt] = useState('')

  const [file, setFile] =
    useState<File | null>(null)

  const [maxCost, setMaxCost] = useState(0.01)

  const [maxLatency, setMaxLatency] = useState(60)

  const [maxTokens, setMaxTokens] = useState(1024)

  const [allowEscalation, setAllowEscalation] =
    useState(true)

  function changeModality(value: Modality) {
    setModality(value)
    setFile(null)
  }

  const accept =
    modality === 'DOCUMENT'
      ? '.pdf,.txt'
      : modality === 'IMAGE'
        ? '.png,.jpg,.jpeg'
        : '.wav'

  return (
    <div className="space-y-6">

      <div>
        <h2 className="text-2xl font-bold">
          Intelligent Inference
        </h2>

        <p className="text-slate-400 mt-2">
          Submit a request and let NeuroRoute select
          the appropriate execution strategy.
        </p>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">

        <section className="panel space-y-6">

          <h3 className="font-semibold">
            Configure Request
          </h3>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">

            {modalities.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                type="button"
                onClick={() => changeModality(id)}
                className={`flex flex-col items-center gap-2 rounded-lg border p-3 text-sm ${
                  modality === id
                    ? 'border-indigo-500 bg-indigo-500/10 text-indigo-300'
                    : 'border-slate-700 text-slate-400 hover:bg-slate-800'
                }`}
              >
                <Icon size={21} />
                {label}
              </button>
            ))}

          </div>

          {modality !== 'TEXT' && (
            <div>
              <label className="text-sm block mb-2">
                Select {modality.toLowerCase()} file
              </label>

              <input
                key={modality}
                type="file"
                accept={accept}
                className="field text-sm"
                onChange={event =>
                  setFile(event.target.files?.[0] ?? null)
                }
              />

              {file && (
                <p className="text-xs text-slate-400 mt-2">
                  {file.name}
                </p>
              )}
            </div>
          )}

          <div>
            <label className="block text-sm mb-2">
              Prompt
            </label>

            <textarea
              className="field resize-y min-h-40"
              placeholder="Enter your inference request..."
              value={prompt}
              maxLength={20000}
              onChange={event => setPrompt(event.target.value)}
            />

            <p className="text-xs text-slate-500 text-right mt-1">
              {prompt.length}/20000
            </p>
          </div>

          {modality === 'TEXT' && (
            <div className="space-y-2">

              <p className="text-xs text-slate-500">
                Example requests
              </p>

              {examples.map(example => (
                <button
                  key={example}
                  type="button"
                  onClick={() => setPrompt(example)}
                  className="block w-full text-left rounded-lg border border-slate-700 p-2 text-sm text-slate-400 hover:bg-slate-800"
                >
                  {example}
                </button>
              ))}

            </div>
          )}

          <div className="border-t border-slate-800 pt-5">

            <h3 className="text-sm font-semibold mb-4">
              Execution Constraints
            </h3>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">

              <label className="text-sm">
                Maximum Cost (USD)

                <input
                  type="number"
                  className="field mt-2"
                  min={0}
                  max={10}
                  step={0.001}
                  value={maxCost}
                  onChange={e => setMaxCost(Number(e.target.value))}
                />
              </label>

              <label className="text-sm">
                Maximum Latency (seconds)

                <input
                  type="number"
                  className="field mt-2"
                  min={1}
                  max={600}
                  value={maxLatency}
                  onChange={e => setMaxLatency(Number(e.target.value))}
                />
              </label>

              <label className="text-sm">
                Maximum Output Tokens

                <input
                  type="number"
                  className="field mt-2"
                  min={1}
                  max={8192}
                  value={maxTokens}
                  onChange={e => setMaxTokens(Number(e.target.value))}
                />
              </label>

              <label className="flex items-center gap-3 text-sm">

                <input
                  type="checkbox"
                  checked={allowEscalation}
                  onChange={e => setAllowEscalation(e.target.checked)}
                  className="accent-indigo-500"
                />

                Allow escalation

              </label>

            </div>

          </div>

          <button
            type="button"
            disabled
            className="primary-button flex items-center justify-center gap-2 w-full"
          >
            <Send size={17} />
            Execute Inference
          </button>

          <p className="text-xs text-slate-500 text-center">
            Request execution will be enabled during API integration.
          </p>

        </section>

        <div className="space-y-6">

          <section className="panel">

            <h3 className="font-semibold">
              Execution Graph
            </h3>

            <div className="min-h-64 flex flex-col items-center justify-center text-slate-500">

              <Workflow size={42} />

              <p className="text-sm mt-4">
                Dynamic execution graph
              </p>

              <p className="text-xs mt-2">
                Graph visualization will be connected next.
              </p>

            </div>

          </section>

          <section className="panel">

            <h3 className="font-semibold">
              Inference Result
            </h3>

            <div className="min-h-40 flex flex-col items-center justify-center text-slate-500">

              <BrainCircuit size={36} />

              <p className="text-sm mt-4">
                Awaiting inference result
              </p>

            </div>

          </section>

        </div>

      </div>

    </div>
  )
}