import node from '@astrojs/node'
import vue from '@astrojs/vue'
import { defineConfig } from 'astro/config'

export default defineConfig({
  output: 'server',
  compressHTML: false,
  adapter: node({ mode: 'standalone' }),
  integrations: [vue()],
  session: false,
  security: {
    csp: {
      directives: [
        'default-src \'self\'',
        'connect-src \'self\'',
        'img-src \'self\' data:',
        'font-src \'self\' data:',
      ],
    },
  },
  vite: {
    build: { assetsInlineLimit: 0 },
    css: { lightningcss: { errorRecovery: true } },
    resolve: { dedupe: ['vue', 'reka-ui'] },
    server: { fs: { allow: ['..'] } },
  },
})
