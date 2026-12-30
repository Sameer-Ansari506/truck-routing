import { API_BASE_URL } from '../../core/config'
import { ApiError, type ApiErrorBody } from '../models/apiError'

const UNREACHABLE_MESSAGE = "Can't reach the trip planner. Check your connection and try again."

function isApiErrorBody(value: unknown): value is ApiErrorBody {
  return (
    typeof value === 'object' &&
    value !== null &&
    'error' in value &&
    typeof (value as ApiErrorBody).error.message === 'string'
  )
}

async function request<T>(path: string, init: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: { 'Content-Type': 'application/json' },
    })
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') throw error
    throw new ApiError(UNREACHABLE_MESSAGE, 'network_error', 0)
  }
  const body: unknown = await response.json().catch(() => null)
  if (!response.ok) {
    if (isApiErrorBody(body)) {
      throw new ApiError(body.error.message, body.error.code, response.status)
    }
    throw new ApiError(UNREACHABLE_MESSAGE, 'unexpected_response', response.status)
  }
  return body as T
}

export const apiClient = {
  get<T>(path: string, params: Record<string, string>, signal?: AbortSignal): Promise<T> {
    const query = new URLSearchParams(params).toString()
    return request<T>(`${path}?${query}`, { method: 'GET', signal })
  },
  post<T>(path: string, body: unknown, signal?: AbortSignal): Promise<T> {
    return request<T>(path, { method: 'POST', body: JSON.stringify(body), signal })
  },
}
