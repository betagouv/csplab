import type { components } from '@/types/api'
import { ERROR_TEXTS, NETWORK_ERROR_TEXT, UNEXPECTED_ERROR_TEXT } from '@/constants/errors'

type ApiError = components['schemas']['ApiError']

export type ApiErrorCode = ApiError['code']

type FieldErrors = Record<string, string[]>

export class HttpError extends Error {
  public readonly code: ApiErrorCode | undefined
  public readonly fields: FieldErrors

  constructor(
    public readonly status: number,
    public readonly statusText: string,
    public readonly data?: unknown,
  ) {
    super(`HTTP ${status}: ${statusText}`)
    this.name = 'HttpError'
    const apiError = asApiError(data)
    this.code = apiError?.code
    this.fields = apiError ? collectFieldErrors(apiError.fields ?? {}) : {}
  }
}

export class NetworkError extends Error {
  constructor(public readonly cause: unknown) {
    super('Network request failed')
    this.name = 'NetworkError'
  }
}

export class ValidationError extends HttpError {
  constructor(
    status: number,
    statusText: string,
    data: unknown,
    public readonly fieldErrors: FieldErrors,
  ) {
    super(status, statusText, data)
    this.name = 'ValidationError'
  }
}

export function isHttpStatus(error: unknown, status: number): boolean {
  return error instanceof HttpError && error.status === status
}

export function hasErrorCode(error: unknown, code: ApiErrorCode): boolean {
  return error instanceof HttpError && error.code === code
}

export function errorText(error: unknown): string {
  if (error instanceof NetworkError) {
    return NETWORK_ERROR_TEXT
  }
  if (error instanceof HttpError && error.code) {
    return ERROR_TEXTS[error.code] ?? UNEXPECTED_ERROR_TEXT
  }
  return UNEXPECTED_ERROR_TEXT
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return Boolean(value) && typeof value === 'object' && !Array.isArray(value)
}

function asApiError(payload: unknown): ApiError | undefined {
  if (isRecord(payload) && typeof payload.code === 'string' && typeof payload.message === 'string') {
    return payload as ApiError
  }
  return undefined
}

const META_KEYS = new Set(['detail', 'status', 'message', 'type'])

export function parseFieldErrors(payload: unknown): FieldErrors {
  if (!isRecord(payload)) {
    return {}
  }
  const apiError = asApiError(payload)
  if (apiError) {
    return collectFieldErrors(apiError.fields ?? {})
  }
  if (payload.status === 'error' && isRecord(payload.details)) {
    return collectFieldErrors(payload.details)
  }
  return collectFieldErrors(payload, META_KEYS)
}

function collectFieldErrors(source: Record<string, unknown>, skippedKeys = new Set<string>()): FieldErrors {
  const out: FieldErrors = {}
  for (const [key, value] of Object.entries(source)) {
    if (skippedKeys.has(key)) {
      continue
    }
    if (Array.isArray(value)) {
      const strings = value.filter((v): v is string => typeof v === 'string')
      if (strings.length > 0) {
        out[key] = strings
      }
    }
    else if (typeof value === 'string') {
      out[key] = [value]
    }
  }
  return out
}
