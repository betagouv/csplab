import type { Router } from 'vue-router'
import { START_LOCATION } from 'vue-router'

// A deploy removes the files of the previous build, which an open tab still imports for the screens it has not shown yet.
export function reloadOnMissingChunk(router: Router): void {
  const missingChunkErrors = new WeakSet<Error>()

  window.addEventListener('vite:preloadError', ({ payload }) => {
    missingChunkErrors.add(payload)
  })

  router.onError((error, to, from) => {
    // The first navigation runs on a page that was just loaded: loading it again would loop.
    if (missingChunkErrors.has(error) && from !== START_LOCATION && navigator.onLine) {
      window.location.assign(router.resolve(to).href)
      return
    }
    console.error(error)
  })
}
