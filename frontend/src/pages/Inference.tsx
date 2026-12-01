
import { useState } from 'react'

import {
  MessageSquare,
  FileText,
  Image,
  Mic,
  Send,
} from 'lucide-react'

import type { Modality, ExecutionConstraints } from '../types'

import type { InferenceResponse } from '../types/api'

import InferenceResult from '../components/inference/InferenceResult'

import {
  executeTextInference,
  executeMultimodalInference,
  uploadDocument,
  getErrorMessage,
} from '../services/api'
import ExecutionGraph from '../components/graph/ExecutionGraph'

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

  const [maxTokens, setMaxTokens] = useState(4096)

  const [allowEscalation, setAllowEscalation] =
    useState(true)

  const [result, setResult] =
    useState<InferenceResponse | null>(null)

  const [loading, setLoading] = useState(false)

  const [error, setError] = useState('')

  async function handleInference() {
    if (loading) return

    setError('')

    if (!prompt.trim()) {
      setError('Please enter a prompt.')
      return
    }

    if (modality !== 'TEXT' && !file) {
      setError('Please select a file.')
      return
    }

    if (
      !Number.isFinite(maxCost) ||
      maxCost < 0 ||
      maxCost > 10 ||
      !Number.isFinite(maxLatency) ||
      maxLatency <= 0 ||
      maxLatency > 600 ||
      !Number.isInteger(maxTokens) ||
      maxTokens < 1 ||
      maxTokens > 8192
    ) {
      setError('Please enter valid execution constraints.')
      return
    }

    const constraints: ExecutionConstraints = {
      max_cost_usd: maxCost,
      max_latency_seconds: maxLatency,
      max_output_tokens: maxTokens,
      allow_escalation: allowEscalation,
    }

    setLoading(true)
    setResult(null)

    try {
      let response: InferenceResponse

      if (modality === 'TEXT') {
        response = await executeTextInference(
          prompt.trim(),
          constraints,
        )
      } else if (modality === 'DOCUMENT') {
        const uploaded = await uploadDocument(file!)

        response = await executeTextInference(
          prompt.trim(),
          constraints,
          [uploaded.document.document_id],
        )
      } else {
        response = await executeMultimodalInference(
          prompt.trim(),
          modality,
          file!,
          constraints,
        )
      }

      setResult(response)

    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  function changeModality(value: Modality) {
    if (loading) return

    setModality(value)
    setFile(null)
    setError('')
    setResult(null)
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
                disabled={loading}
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
                disabled={loading}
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
              disabled={loading}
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
                  disabled={loading}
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
            disabled={loading || !prompt.trim() || (modality !== 'TEXT' && !file)}
            onClick={handleInference}
            className="primary-button flex items-center justify-center gap-2 w-full"
          >
            <Send size={17} />
            {loading ? 'Executing...' : 'Execute Inference'}
          </button>

          {error && (
            <div role="alert" className="rounded-lg border border-red-900 bg-red-950/30 p-3 text-sm text-red-300">
              {error}
            </div>
          )}

          <p className="text-xs text-slate-500 text-center">
            Routing, verification and resource limits are managed automatically.
          </p>

        </section>

        <div className="space-y-6">

          <section className="panel">

            <h3 className="font-semibold">
              Execution Graph
            </h3>

            <ExecutionGraph
              key={result?.execution_id ?? 'empty'}
              graph={result?.graph ?? null}
              nodeResults={result?.node_results}
            />

          </section>

          <section className="panel">

            <h3 className="font-semibold">
              Inference Result
            </h3>

            <InferenceResult
              result={result}
              loading={loading}
            />

          </section>

        </div>

      </div>

    </div>
  )
}