import { beforeEach, describe, expect, it, vi } from 'vitest'
import { defineComponent } from 'vue'
import { createMemoryHistory, createRouter } from 'vue-router'
import { reloadOnMissingChunk } from './missingChunk'

const missingChunk = new TypeError('Failed to fetch dynamically imported module')

function importMissingChunk(): Promise<never> {
  window.dispatchEvent(Object.assign(new Event('vite:preloadError'), { payload: missingChunk }))
  return Promise.reject(missingChunk)
}

function createReloadingRouter() {
  const router = createRouter({
    history: createMemoryHistory('/ats/'),
    routes: [
      { path: '/ouvert', component: defineComponent({ render: () => null }) },
      { path: '/absent', component: importMissingChunk },
      { path: '/en-erreur', component: () => Promise.reject(new Error('unexpected')) },
    ],
  })
  reloadOnMissingChunk(router)
  return router
}

describe('reloadOnMissingChunk', () => {
  const assign = vi.fn()

  beforeEach(() => {
    vi.stubGlobal('location', { assign })
    vi.spyOn(console, 'error').mockImplementation(() => {})
    return () => vi.unstubAllGlobals()
  })

  it('loads the requested screen from the server when its file is gone', async () => {
    const router = createReloadingRouter()
    await router.push('/ouvert')

    await expect(router.push('/absent?page=2')).rejects.toBe(missingChunk)

    expect(assign).toHaveBeenCalledExactlyOnceWith('/ats/absent?page=2')
    expect(console.error).not.toHaveBeenCalled()
  })

  it('does not load again a page whose first screen is missing', async () => {
    const router = createReloadingRouter()

    await expect(router.push('/absent')).rejects.toBe(missingChunk)

    expect(assign).not.toHaveBeenCalled()
    expect(console.error).toHaveBeenCalledWith(missingChunk)
  })

  it('leaves the page in place when the browser is offline', async () => {
    vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(false)
    const router = createReloadingRouter()
    await router.push('/ouvert')

    await expect(router.push('/absent')).rejects.toBe(missingChunk)

    expect(assign).not.toHaveBeenCalled()
    expect(console.error).toHaveBeenCalledWith(missingChunk)
  })

  it('leaves the page in place on any other navigation error', async () => {
    const router = createReloadingRouter()
    await router.push('/ouvert')

    await expect(router.push('/en-erreur')).rejects.toThrow('unexpected')

    expect(assign).not.toHaveBeenCalled()
    expect(console.error).toHaveBeenCalledWith(new Error('unexpected'))
  })
})
