import { PiniaColada, PiniaColadaQueryHooksPlugin } from '@pinia/colada'
import * as Sentry from '@sentry/vue'
import { createHead } from '@unhead/vue/client'
import { createPinia } from 'pinia'
import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import { reloadOnMissingChunk } from '@/router/missingChunk'
import { routes } from '@/router/routes'
import App from './App.vue'
import '@/app/icons'
import '@/styles/index.css'

const SENSITIVE_KEYS = ['forwarded', '-ip', 'remote-', 'via', '-user']

const router = createRouter({
  history: createWebHistory('/ats/'),
  routes,
})
reloadOnMissingChunk(router)

const app = createApp(App)
const pinia = createPinia()
app.use(pinia)
app.use(PiniaColada, {
  queryOptions: {
    staleTime: 5 * 60 * 1000,
    refetchOnWindowFocus: false,
  },
  plugins: [
    PiniaColadaQueryHooksPlugin({
      onError(error) {
        Sentry.captureException(error)
      },
    }),
  ],
})
app.use(router)
app.use(createHead())

if (import.meta.env.PROD && import.meta.env.VITE_SENTRY_DSN) {
  Sentry.init({
    app,
    dsn: import.meta.env.VITE_SENTRY_DSN,
    environment: import.meta.env.VITE_SENTRY_ENVIRONMENT ?? 'production',
    release: import.meta.env.VITE_SENTRY_RELEASE,
    tracesSampleRate: 0,
    dataCollection: {
      userInfo: false,
      cookies: false,
      httpHeaders: {
        request: { deny: SENSITIVE_KEYS },
        response: { deny: SENSITIVE_KEYS },
      },
      httpBodies: [],
      urlQueryParams: { deny: SENSITIVE_KEYS },
      genAI: { inputs: false, outputs: false },
      mcp: { inputs: false, outputs: false },
      databaseQueryData: false,
      queues: false,
      graphQL: { document: false, variables: false },
    },
  })
}

app.mount('#ats-app')
