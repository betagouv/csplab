import type { Preview } from '@storybook/vue3'
import type { RequestHandler } from 'msw'
import { PiniaColada } from '@pinia/colada'
import { setup } from '@storybook/vue3'
import { createHead } from '@unhead/vue/client'
import { getResponse } from 'msw'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { routes } from '../src/router/routes'
import '../src/app/icons'
import '../src/styles/index.css'
import './storybook.css'

const storybookRouter = createRouter({
  history: createMemoryHistory(),
  routes: [{ path: '/:pathMatch(.*)*', component: { template: '<div />' } }],
})

const nativeFetch = globalThis.fetch

// A story with parameters.appRoute renders the application at that route, and answers its API calls with parameters.apiHandlers.
setup(async (app, context) => {
  const appRoute: string | undefined = context?.parameters.appRoute
  if (!appRoute) {
    globalThis.fetch = nativeFetch
    app.use(storybookRouter)
    return
  }

  const handlers: RequestHandler[] = context?.parameters.apiHandlers?.() ?? []
  globalThis.fetch = async (input, init) =>
    await getResponse(handlers, new Request(input, init)) ?? new Response(null, { status: 404 })

  const router = createRouter({ history: createMemoryHistory(), routes })
  await router.push(appRoute)
  app.use(createPinia())
  app.use(PiniaColada, { queryOptions: { staleTime: 5 * 60 * 1000, refetchOnWindowFocus: false } })
  app.use(router)
  app.use(createHead())
})

function applyTheme(theme: string) {
  localStorage.setItem('csp_color_mode', theme)
  document.documentElement.setAttribute('data-fr-theme', theme)
}

const preview: Preview = {
  initialGlobals: {
    theme: 'light',
  },
  globalTypes: {
    theme: {
      description: 'Thème DSFR',
      toolbar: {
        title: 'Thème',
        icon: 'contrast',
        items: [
          { value: 'light', title: 'Clair', icon: 'sun' },
          { value: 'dark', title: 'Sombre', icon: 'moon' },
        ],
        dynamicTitle: true,
      },
    },
  },
  decorators: [
    (story, context) => {
      applyTheme(context.globals.theme ?? 'light')
      return { components: { story }, template: '<story />' }
    },
  ],
  parameters: {
    options: {
      storySort: {
        method: 'alphabetical',
        locales: 'fr-FR',
        order: [
          'Système de design',
          [
            'Introduction',
            'DDR',
          ],
          'Fondations',
          'Éléments',
          [
            'Génériques',
            'ATS',
          ],
          'Compositions',
          [
            'Layout',
            'Génériques',
            'ATS',
          ],
        ],
      },
    },
  },
}

export default preview
