<script setup lang="ts">
import type { App } from 'vue'
import type { PlaceGrille } from '../evaluation/installer'
import { PiniaColada } from '@pinia/colada'
import { createHead } from '@unhead/vue/client'
import { createPinia } from 'pinia'
import { createApp, h, onBeforeUnmount, onMounted, ref, useTemplateRef } from 'vue'
import { createMemoryHistory, createRouter, RouterView } from 'vue-router'
import CspToaster from '@/components/base/CspToast/CspToaster.vue'
import CspSidebarProvider from '@/components/layout/CspSidebar/CspSidebarProvider.vue'
import { routes } from '@/router/routes'
import { installerEvaluation, routesAvecEvaluation } from '../evaluation/installer'
import AtsSidebar from '../variants/mvp/AtsSidebar.vue'
import { useNav } from '../variants/mvp/nav'
import BoutonParametres from './BoutonParametres.vue'
import ClotureRecrutement from './ClotureRecrutement.vue'
import { appliquerColonnes } from './colonnes'
import ComparatifRolesRecrutement from './ComparatifRolesRecrutement.vue'
import ComparatifTypes from './ComparatifTypes.vue'
import { ORGANISME_UUID, uuidDe } from './donnees'
import { installerFauxServeur } from './faux-serveur'
import LienOffre from './LienOffre.vue'
import { adapterOnglets, installerParametresRecrutement } from './parametres-recrutement'
import { appliquerRoles } from './roles'
import { appliquerVocabulaire } from './vocabulaire'

// Les vrais écrans « Recrutements » de l'application (liste, recrutement, candidatures, équipe, étapes), à côté du
// menu du proto. Ils tournent dans une petite application à part (son propre routeur, ses requêtes) dont les appels
// au serveur sont servis par le faux serveur. Quitter le parcours Recrutements ramène dans le proto.
// `zone` : « parametres » ouvre les vrais Paramètres de l'organisme (membres, étapes, étiquettes ; Alice, 01/12/2026).
// `chemin` : sous-page d'un recrutement à ouvrir directement (ex. « grille », « candidatures/<uuid>/evaluation »).
const props = defineProps<{ offreId?: string, vue?: 'etapes' | 'equipe', zone?: 'recrutements' | 'parametres', chemin?: string, grille?: PlaceGrille }>()
const { aller } = useNav()

const ORGANISME = `/organismes/${ORGANISME_UUID}`
const BASE = `${ORGANISME}/recrutements`
// Menu latéral : suit l'écran affiché (recrutements ou paramètres).
const actif = ref<'recrutements' | 'parametres'>(props.zone ?? 'recrutements')
const cible = useTemplateRef<HTMLElement>('cible')
let app: App | undefined

let remettreColonnes: (() => void) | undefined
let remettreRoles: (() => void) | undefined
let arreterVocabulaire: (() => void) | undefined
let remettreOnglets: (() => void) | undefined
let retirerEvaluation: (() => void) | undefined

onMounted(() => {
  installerFauxServeur()
  remettreColonnes = appliquerColonnes()
  remettreRoles = appliquerRoles()
  arreterVocabulaire = appliquerVocabulaire()
  remettreOnglets = adapterOnglets()
  retirerEvaluation = installerEvaluation(props.grille)
  // L'application démarre directement sur le parcours Recrutements (sans passer par son accueil).
  const history = createMemoryHistory()
  const SOUS_PAGES = { etapes: '/parametres/etapes', equipe: '/parametres/equipe' }
  history.replace(props.zone === 'parametres' ? ORGANISME : props.offreId ? `${BASE}/${uuidDe(props.offreId)}${props.vue ? SOUS_PAGES[props.vue] : props.chemin ? `/${props.chemin}` : ''}` : BASE)
  const router = createRouter({ history, routes: routesAvecEvaluation(routes, props.grille) })
  installerParametresRecrutement(router)
  // Recrutements et paramètres de l'organisme restent dans l'application ; le reste (accueil…) ramène au proto.
  router.beforeEach((to) => {
    if (to.path.startsWith(ORGANISME) && !to.path.startsWith(`${ORGANISME}/accueil`)) {
      return true
    }
    aller({ nom: 'offres' })
    return false
  })
  router.afterEach((to) => {
    actif.value = to.path.startsWith(BASE) ? 'recrutements' : 'parametres'
  })

  app = createApp({ render: () => h(CspToaster, null, () => [h(RouterView), h(BoutonParametres), h(ClotureRecrutement), h(LienOffre, { onOuvrir: (id: string) => aller({ nom: 'offre', id }) }), h(ComparatifTypes), h(ComparatifRolesRecrutement)]) })
  app.use(createPinia())
  app.use(PiniaColada, { queryOptions: { refetchOnWindowFocus: false } })
  app.use(router)
  app.use(createHead())
  app.mount(cible.value!)
})

onBeforeUnmount(() => {
  app?.unmount()
  remettreColonnes?.()
  remettreRoles?.()
  arreterVocabulaire?.()
  remettreOnglets?.()
  retirerEvaluation?.()
})
</script>

<template>
  <CspSidebarProvider :default-expanded="true">
    <div class="vraies-pages">
      <AtsSidebar :actif="actif" />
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

<style lang="scss">
// Kanban des candidatures d'un recrutement (Alice, 02/12/2026), pour gagner de la place : ni statut visible par le
// candidat en pied de colonne, ni liseré de couleur en tête ; dans la barre du dessus, le mode de vue (Kanban, Liste),
// la recherche et « Filtres » ont la même hauteur. Limité au proto ; le code de l'application n'est pas modifié.
.vraies-pages {
  // Sélecteurs renforcés pour passer devant les styles du composant.
  .candidatures-kanban-board .candidature-kanban-column {
    border-top: 0;
  }

  .candidatures-kanban-board .candidature-kanban-column__hint {
    display: none;
  }

  // Mode de vue, nombre de candidatures, recherche et filtres toujours sur une seule ligne : en fenêtre étroite, c'est la
  // recherche qui rétrécit (Alice, 02 et 03/12/2026). Sauf pendant une sélection, qui ajoute des boutons.
  .csp-table-toolbar:has(.csp-segmented):not(.csp-table-toolbar--selection) {
    flex-wrap: nowrap;

    .csp-table-toolbar__status,
    .csp-table-toolbar__actions {
      flex-wrap: nowrap;
    }

    .csp-table-toolbar__status {
      flex-shrink: 0;
    }

    .csp-table-toolbar__actions .csp-search-bar {
      flex: 0 1 20rem;
      min-width: 0;
    }

    .csp-btn {
      flex-shrink: 0;
    }
  }

  .csp-table-toolbar {
    --proto-hauteur-barre: 2.25rem;

    .csp-segmented__element label {
      padding-block: calc((var(--proto-hauteur-barre) - 1.5rem) / 2);
    }

    .csp-search-bar__field,
    .csp-search-bar__input {
      height: var(--proto-hauteur-barre);
    }

    .csp-btn {
      min-height: var(--proto-hauteur-barre);
      height: var(--proto-hauteur-barre);
      padding-block: 0;
    }
  }
}
</style>
