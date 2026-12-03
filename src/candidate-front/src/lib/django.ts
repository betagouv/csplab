const DJANGO_URL = process.env.DJANGO_URL ?? 'http://127.0.0.1:8000'

const FORWARDED_REQUEST_HEADERS = ['accept', 'cookie', 'content-type', 'x-csrftoken']

export async function callDjango(request: Request, path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers()
  for (const name of FORWARDED_REQUEST_HEADERS) {
    const value = request.headers.get(name)
    if (value) {
      headers.set(name, value)
    }
  }
  return fetch(new URL(path, DJANGO_URL), { ...init, headers, redirect: 'manual' })
}

export function forwardCookies(from: Response, to: Headers): void {
  for (const cookie of from.headers.getSetCookie()) {
    to.append('set-cookie', cookie)
  }
}

export async function fetchDjangoJson<T>(request: Request, path: string, responseHeaders: Headers): Promise<T> {
  const response = await callDjango(request, path)
  forwardCookies(response, responseHeaders)
  if (!response.ok) {
    throw new Error(`${response.status} ${path}`)
  }
  return response.json() as Promise<T>
}

export async function relay(request: Request, path: string): Promise<Response> {
  const response = await callDjango(request, path, {
    method: request.method,
    body: request.method === 'GET' ? undefined : await request.arrayBuffer(),
  })
  const headers = new Headers({ 'content-type': response.headers.get('content-type') ?? 'application/json' })
  forwardCookies(response, headers)
  return new Response(response.body, { status: response.status, headers })
}
