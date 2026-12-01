<script setup lang="ts">
import type { App } from 'vue'
import { PiniaColada } from '@pinia/colada'
import { createHead } from '@unhead/vue/client'
import { createPinia } from 'pinia'
import { createApp, h, onBeforeUnmount, onMounted, useTemplateRef } from 'vue'
import { createMemoryHistory, createRouter, RouterView } from 'vue-router'
import CspToaster from '@/components/base/CspToast/CspToaster.vue'
import CspSidebarProvider from '@/components/layout/CspSidebar/CspSidebarProvider.vue'
import { RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES, RECRUTEMENT_ETAPES_ROUTE_NAME } from '@/router/names'
import { routes } from '@/router/routes'
import AtsSidebar from '../variants/mvp/AtsSidebar.vue'
import { useNav } from '../variants/mvp/nav'
import { sauvegarder } from '../variants/mvp/store'
import BoutonPreparation from './BoutonPreparation.vue'
import { appliquerColonnes } from './colonnes'
import { offreDe, ORGANISME_UUID, uuidDe } from './donnees'
import { installerFauxServeur } from './faux-serveur'

// Les vrais écrans « Recrutements » de l'application (liste, recrutement, candidatures, équipe, étapes), à côté du
// menu du proto. Ils tournent dans une petite application à part (son propre routeur, ses requêtes) dont les appels
// au serveur sont servis par le faux serveur. Quitter le parcours Recrutements ramène dans le proto.
const props = defineProps<{ offreId?: string, vue?: 'etapes' | 'equipe' }>()
const { aller } = useNav()

const BASE = `/organismes/${ORGANISME_UUID}/recrutements`
const cible = useTemplateRef<HTMLElement>('cible')
let app: App | undefined

let remettreColonnes: (() => void) | undefined

onMounted(() => {
  installerFauxServeur()
  remettreColonnes = appliquerColonnes()
  // L'application démarre directement sur le parcours Recrutements (sans passer par son accueil).
  const history = createMemoryHistory()
  const SOUS_PAGES = { etapes: '/etapes-recrutement', equipe: '/equipe' }
  history.replace(props.offreId ? `${BASE}/${uuidDe(props.offreId)}${props.vue ? SOUS_PAGES[props.vue] : ''}` : BASE)
  const router = createRouter({ history, routes })
  router.beforeEach((to) => {
    if (to.path.startsWith(BASE)) {
      return true
    }
    aller({ nom: 'offres' })
    return false
  })
  // Variante « pont » : ouvrir les étapes ou l'équipe d'un recrutement compte comme « vérifié ».
  router.afterEach((to) => {
    const o = offreDe(String(to.params.recrutementUuid ?? ''))
    const point = to.name === RECRUTEMENT_ETAPES_ROUTE_NAME ? 'etapes' : to.name === RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES.equipe ? 'equipe' : null
    if (o?.preparation && point && !o.preparation[point]) {
      o.preparation[point] = true
      sauvegarder()
    }
  })

  app = createApp({ render: () => h(CspToaster, null, () => [h(RouterView), h(BoutonPreparation)]) })
  app.use(createPinia())
  app.use(PiniaColada, { queryOptions: { refetchOnWindowFocus: false } })
  app.use(router)
  app.use(createHead())
  app.mount(cible.value!)
})

onBeforeUnmount(() => {
  app?.unmount()
  remettreColonnes?.()
})
</script>

<template>
  <CspSidebarProvider :default-expanded="true">
    <div class="vraies-pages">
      <AtsSidebar actif="recrutements" />
      <div
        ref="cible"
        class="vraies-pages__main"
      />
    </div>
  </CspSidebarProvider>
</template>

<style scoped lang="scss">
.vraies-pages {
  display: flex;
  height: 100vh;
  background: var(--background-default-grey);
  color: var(--text-default-grey);
}

// Comme la zone principale de l'application (CspAppShell).
.vraies-pages__main {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
  min-height: 0;
  overflow: auto;
}
</style>
