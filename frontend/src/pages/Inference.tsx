
import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'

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
import IdleCanvas from '../components/graph/IdleCanvas'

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

const defaultOutputTokens: Record<Modality, number> = {
  TEXT: 4096,
  DOCUMENT: 2048,
  IMAGE: 512,
  AUDIO: 1024,
}

const maximumOutputTokens: Record<Modality, number> = {
  TEXT: 8192,
  DOCUMENT: 8192,
  IMAGE: 1000,
  AUDIO: 8192,
}

function resolveModality(value: string | null): Modality {
  switch (value?.toUpperCase()) {
    case 'DOCUMENT':
      return 'DOCUMENT'
    case 'IMAGE':
      return 'IMAGE'
    case 'AUDIO':
      return 'AUDIO'
    default:
      return 'TEXT'
  }
}

export default function Inference() {

  const [searchParams, setSearchParams] = useSearchParams()

  const modality = resolveModality(searchParams.get('modality'))

  const [prompt, setPrompt] = useState('')

  const [file, setFile] =
    useState<File | null>(null)

  const [maxCost, setMaxCost] = useState(0.01)

  const [maxLatency, setMaxLatency] = useState(60)

  const [maxTokens, setMaxTokens] = useState(defaultOutputTokens[modality])

  const [allowEscalation, setAllowEscalation] =
    useState(true)

  const [result, setResult] =
    useState<InferenceResponse | null>(null)

  const [loading, setLoading] = useState(false)

  const [error, setError] = useState('')

  const [previousModality, setPreviousModality] =
    useState(modality)

  if (previousModality !== modality) {
    setPreviousModality(modality)
    setFile(null)
    setError('')
    setResult(null)
    setMaxTokens(defaultOutputTokens[modality])
  }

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
      maxTokens > maximumOutputTokens[modality]
    ) {
      setError(`Please enter valid execution constraints. Maximum output tokens for this modality: ${maximumOutputTokens[modality]}.`)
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
    if (loading || value === modality) return

    setSearchParams(
      { modality: value.toLowerCase() },
      { replace: true }
    )
  }

  const accept =
    modality === 'DOCUMENT'
      ? '.pdf,.txt'
      : modality === 'IMAGE'
        ? '.png,.jpg,.jpeg'
        : '.wav'

  return (
    <div className="nr-studio">
      <div className="nr-studio-heading">
        <div>
          <div className="nr-eyebrow">
            <span className="nr-status-dot" />
            01 / INTELLIGENT EXECUTION
          </div>

          <h1>Inference studio<span>.</span></h1>

          <p>Every request. A different computational path.</p>
        </div>

        <div className="nr-adaptive-label">
          <span />
          ADAPTIVE MODE
        </div>
      </div>

      <section className="nr-studio-surface">
        <div className="nr-canvas-header">
          <div>
            <h2>Execution canvas</h2>

            <p>
              {result
                ? `Execution / ${result.execution_id.slice(0, 8)}`
                : 'Request-specific computational architecture'}
            </p>
          </div>

          <span className="nr-canvas-state">
            {loading
              ? 'PROCESSING'
              : result
                ? result.status
                : 'READY'}
          </span>
        </div>

        <div className="nr-canvas-body">
          {result ? (
            <ExecutionGraph
              key={result.execution_id}
              graph={result.graph ?? null}
              nodeResults={result.node_results}
            />
          ) : (
            <IdleCanvas
              key={loading ? 'processing' : 'idle'}
              loading={loading}
            />
          )}
        </div>

        <div className="nr-composer-wrap">
          <div className="nr-composer">
            <div className="nr-modality-switch">
              {modalities.map(({ id, label, icon: Icon }) => (
                <button
                  key={id}
                  type="button"
                  disabled={loading}
                  onClick={() => changeModality(id)}
                  aria-pressed={modality === id}
                  className={
                    modality === id
                      ? 'nr-modality-button is-active'
                      : 'nr-modality-button'
                  }
                >
                  <Icon size={17} />
                  {label}
                </button>
              ))}
            </div>

            {modality !== 'TEXT' && (
              <div
                className="nr-upload-zone"
                onDragOver={event => event.preventDefault()}
                onDrop={event => {
                  event.preventDefault()

                  if (loading) return

                  const dropped = event.dataTransfer.files[0]

                  if (!dropped) return

                  const extension = dropped.name
                    .slice(dropped.name.lastIndexOf('.'))
                    .toLowerCase()

                  if (!accept.split(',').includes(extension)) {
                    setError('Unsupported file format.')
                    return
                  }

                  setFile(dropped)
                  setError('')
                }}
              >
                <label
                  htmlFor="nr-upload"
                  className="nr-upload-label"
                >
                  {file
                    ? file.name
                    : `Drop your ${modality.toLowerCase()} file here`}

                  <span>
                    {file
                      ? 'Click to replace'
                      : `Browse files / ${accept}`}
                  </span>
                </label>

                <input
                  id="nr-upload"
                  key={modality}
                  type="file"
                  accept={accept}
                  disabled={loading}
                  className="nr-file-input"
                  onChange={event => {
                    setFile(event.target.files?.[0] ?? null)
                    setError('')
                  }}
                />

                {file && (
                  <button
                    type="button"
                    disabled={loading}
                    className="nr-remove-file"
                    onClick={() => {
                      setFile(null)

                      const input =
                        document.getElementById('nr-upload')

                      if (input instanceof HTMLInputElement) {
                        input.value = ''
                      }
                    }}
                  >
                    Remove
                  </button>
                )}
              </div>
            )}

            <textarea
              className="nr-prompt"
              aria-label="Inference prompt"
              placeholder={
                modality === 'TEXT'
                  ? 'What would you like to explore?'
                  : 'Ask a question about your uploaded file...'
              }
              value={prompt}
              disabled={loading}
              maxLength={20000}
              onChange={event => setPrompt(event.target.value)}
            />

            <div className="nr-prompt-counter">
              {prompt.length.toLocaleString()} / 20,000
            </div>

            <details className="nr-constraint-details">
              <summary>
                <span>Execution constraints</span>

                <span className="nr-constraint-summary">
                  ${maxCost} &middot; {maxLatency}s &middot; {maxTokens} tokens
                </span>
              </summary>

              <div className="nr-constraint-grid">
                <label>
                  Maximum cost (USD)

                  <input
                    className="field"
                    type="number"
                    min={0}
                    max={10}
                    step={0.001}
                    disabled={loading}
                    value={maxCost}
                    onChange={event =>
                      setMaxCost(Number(event.target.value))
                    }
                  />
                </label>

                <label>
                  Maximum latency (seconds)

                  <input
                    className="field"
                    type="number"
                    min={1}
                    max={600}
                    disabled={loading}
                    value={maxLatency}
                    onChange={event =>
                      setMaxLatency(Number(event.target.value))
                    }
                  />
                </label>

                <label>
                  Maximum output tokens

                  <input
                    className="field"
                    type="number"
                    min={1}
                    max={maximumOutputTokens[modality]}
                    disabled={loading}
                    value={maxTokens}
                    onChange={event =>
                      setMaxTokens(Number(event.target.value))
                    }
                  />
                </label>

                <label className="nr-escalation-setting">
                  <input
                    type="checkbox"
                    checked={allowEscalation}
                    disabled={loading}
                    onChange={event =>
                      setAllowEscalation(event.target.checked)
                    }
                  />

                  Allow model escalation
                </label>
              </div>
            </details>

            <div className="nr-composer-footer">
              <div className="nr-composer-note">
                <span />
                Automatic routing and verification
              </div>

              <button
                type="button"
                disabled={
                  loading ||
                  !prompt.trim() ||
                  (modality !== 'TEXT' && !file)
                }
                onClick={handleInference}
                className="nr-run-button"
              >
                {loading ? 'Processing request' : 'Run inference'}

                <Send size={17} />
              </button>
            </div>

            {error && (
              <div role="alert" className="nr-error">
                {error}
              </div>
            )}
          </div>

          {modality === 'TEXT' && !result && (
            <div className="nr-examples">
              <span>TRY A REQUEST</span>

              {examples.map(example => (
                <button
                  key={example}
                  type="button"
                  disabled={loading}
                  onClick={() => setPrompt(example)}
                >
                  {example}
                </button>
              ))}
            </div>
          )}
        </div>
      </section>

      {(result || loading) && (
        <section className="nr-result-surface">
          <div className="nr-section-kicker">
            <span>02 / INFERENCE OUTPUT</span>
            <span>EXECUTION OBSERVABILITY</span>
          </div>

          <div className="nr-result-heading">
            <h2>Execution intelligence<span>.</span></h2>

            <p>
              Response, model decisions, verification and
              measured resource consumption.
            </p>
          </div>

          <InferenceResult
            key={result?.execution_id ?? 'loading'}
            result={result}
            loading={loading}
          />
        </section>
      )}
    </div>
  )
}
