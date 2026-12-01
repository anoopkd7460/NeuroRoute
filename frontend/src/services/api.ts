import axios from 'axios'

import type {
  ExecutionConstraints,
  MetricsSummary,
} from '../types'

import type {
  HealthResponse,
  DocumentUploadResponse,
  InferenceResponse,
  ExecutionHistoryResponse,
  ExecutionTrace,
  ModelsResponse,
} from '../types/api'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  'http://127.0.0.1:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
})

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const data = error.response?.data

    if (typeof data?.error?.message === 'string') {
      return data.error.message
    }

    if (typeof data?.detail === 'string') {
      return data.detail
    }

    if (Array.isArray(data?.detail)) {
      return data.detail
        .map((item: { msg?: string }) =>
          item.msg || 'Invalid request',
        )
        .join('; ')
    }

    if (error.code === 'ECONNABORTED') {
      return 'Request timed out. Check the execution history before retrying.'
    }

    if (!error.response) {
      return 'Unable to connect to the NeuroRoute backend.'
    }

    return `Request failed: HTTP ${error.response.status}`
  }

  if (error instanceof Error) {
    return error.message
  }

  return 'An unexpected error occurred.'
}

export async function getHealth(): Promise<HealthResponse> {
  const response = await api.get<HealthResponse>(
    '/health',
    { timeout: 5000 },
  )

  return response.data
}

export async function getModels(): Promise<ModelsResponse> {
  const response = await api.get<ModelsResponse>(
    '/models',
  )

  return response.data
}

export async function uploadDocument(
  file: File,
): Promise<DocumentUploadResponse> {
  const form = new FormData()

  form.append('file', file)

  const response = await api.post<DocumentUploadResponse>(
    '/documents',
    form,
  )

  return response.data
}

export async function executeTextInference(
  prompt: string,
  constraints: ExecutionConstraints,
  documentIds: string[] = [],
): Promise<InferenceResponse> {
  const response = await api.post<InferenceResponse>(
    '/inference',
    {
      prompt,
      modality:
        documentIds.length > 0 ? 'DOCUMENT' : 'TEXT',
      document_ids: documentIds,
      constraints,
    },
    {
      timeout:
        Math.max(120, constraints.max_latency_seconds + 30)
        * 1000,
    },
  )

  return response.data
}

export async function executeMultimodalInference(
  prompt: string,
  modality: 'IMAGE' | 'AUDIO',
  file: File,
  constraints: ExecutionConstraints,
): Promise<InferenceResponse> {
  const form = new FormData()

  form.append('prompt', prompt)
  form.append('modality', modality)
  form.append('file', file)

  form.append(
    'max_cost_usd',
    String(constraints.max_cost_usd),
  )

  form.append(
    'max_latency_seconds',
    String(constraints.max_latency_seconds),
  )

  form.append(
    'max_output_tokens',
    String(constraints.max_output_tokens),
  )

  form.append(
    'allow_escalation',
    String(constraints.allow_escalation),
  )

  const response = await api.post<InferenceResponse>(
    '/inference/multimodal',
    form,
    {
      timeout:
        Math.max(120, constraints.max_latency_seconds + 30)
        * 1000,
    },
  )

  return response.data
}

export async function getExecutions(
  limit = 20,
): Promise<ExecutionHistoryResponse> {
  const response = await api.get<ExecutionHistoryResponse>(
    '/executions',
    {
      params: { limit },
    },
  )

  return response.data
}

export async function getExecution(
  executionId: string,
): Promise<ExecutionTrace> {
  const response = await api.get<ExecutionTrace>(
    `/executions/${encodeURIComponent(executionId)}`,
  )

  return response.data
}

export async function getMetricsSummary(): Promise<MetricsSummary> {
  const response = await api.get<MetricsSummary>(
    '/metrics/summary',
  )

  return response.data
}