import { ref } from 'vue'

export interface Employer {
  id: number
  name: string
}

export const employer = ref<Employer | null>(null)

let field: HTMLInputElement | null = null

export function bindEmployerField(fieldId: string): void {
  if (typeof document === 'undefined') {
    return
  }
  const input = document.getElementById(fieldId)
  if (!(input instanceof HTMLInputElement) || input === field) {
    return
  }
  field = input
  employer.value = input.value
    ? { id: Number(input.value), name: input.dataset.employerName ?? '' }
    : null
}

export function chooseEmployer(next: Employer | null): void {
  employer.value = next
  const value = next ? String(next.id) : ''
  if (!field || field.value === value) {
    return
  }
  field.value = value
  field.dispatchEvent(new Event('change', { bubbles: true }))
}

export async function fetchJson<T>(url: string, params: Record<string, string>, signal?: AbortSignal): Promise<T> {
  const response = await fetch(`${url}?${new URLSearchParams(params)}`, {
    headers: { Accept: 'application/json' },
    signal,
  })
  if (!response.ok) {
    throw new Error(`${response.status} ${url}`)
  }
  return response.json() as Promise<T>
}
