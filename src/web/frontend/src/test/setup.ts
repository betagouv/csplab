import { cleanup } from '@testing-library/vue'
import { createHead } from '@unhead/vue/client'
import { config } from '@vue/test-utils'
import { afterAll, afterEach, beforeAll, vi } from 'vitest'
import { useToast } from '@/composables/ui/useToast'
import { createMediaQueryMock } from './browser'
import { makeUser } from './fixtures/utilisateur'
import { server } from './server'
import '@testing-library/jest-dom/vitest'
import '@/app/icons'

config.global.plugins.push(createHead())

vi.mock('@/api/utilisateur', async importOriginal => ({
  ...await importOriginal<typeof import('@/api/utilisateur')>(),
  getMe: vi.fn(async () => makeUser([])),
}))

const unhandledRequests: string[] = []
const consoleMessages: string[] = []

const { warn, error } = console
console.warn = (...args: unknown[]) => {
  consoleMessages.push(`console.warn: ${String(args[0])}`)
  warn(...args)
}
console.error = (...args: unknown[]) => {
  consoleMessages.push(`console.error: ${String(args[0])}`)
  error(...args)
}

server.events.on('request:unhandled', ({ request }) => {
  unhandledRequests.push(`${request.method} ${request.url}`)
})

beforeAll(() => {
  server.listen({ onUnhandledFrame: 'error' })
  Element.prototype.scrollIntoView = vi.fn()
  Object.defineProperty(document, 'fonts', { value: { ready: Promise.resolve() } })
  Element.prototype.hasPointerCapture = vi.fn(() => false)
  Element.prototype.releasePointerCapture = vi.fn()
  globalThis.ResizeObserver = class {
    observe = vi.fn()
    unobserve = vi.fn()
    disconnect = vi.fn()
  }
  Object.defineProperty(window, 'matchMedia', {
    configurable: true,
    writable: true,
    value: () => createMediaQueryMock(false),
  })
})

afterEach(() => {
  cleanup()
  server.resetHandlers()
  const { toasts, dismissToast } = useToast()
  toasts.value.forEach(toast => dismissToast(toast.id))
  const requests = unhandledRequests.splice(0)
  if (requests.length > 0) {
    throw new Error(`Requests without a Mock Service Worker handler: ${requests.join(', ')}`)
  }
  const messages = consoleMessages.splice(0)
  if (messages.length > 0) {
    throw new Error(`Test wrote to the console:\n${messages.join('\n')}`)
  }
})

afterAll(() => {
  server.close()
})
