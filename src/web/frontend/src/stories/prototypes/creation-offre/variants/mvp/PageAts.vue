<script setup lang="ts" generic="T extends string = string">
import type { CspBreadcrumbItem } from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
import type { CspTabItem } from '@/components/base/CspTabs/CspTabs.vue'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspToaster from '@/components/base/CspToast/CspToaster.vue'
import CspPageContainer from '@/components/layout/CspPageContainer/CspPageContainer.vue'
import CspPageHeader from '@/components/layout/CspPageHeader/CspPageHeader.vue'
import CspSidebarProvider from '@/components/layout/CspSidebar/CspSidebarProvider.vue'
import AtsSidebar from './AtsSidebar.vue'
import { useNav } from './nav'

// Cadre commun d'une page, calqué sur les pages de l'application : menu latéral, en-tête du design system
// (fil d'Ariane, retour, titre, sous-titre ou métadonnées, actions), onglets avec icônes, notification.
const props = withDefaults(defineProps<{
  actif: 'accueil' | 'fiches' | 'offres' | 'autorisations' | 'recrutements' | 'parametres'
  titre: string
  sousTitre?: string
  /** Fil d'Ariane après « Accueil » ; `to` est un chemin du menu (/fiches, /offres…). */
  fil?: { label: string, to?: string }[]
  /** Chemin du bouton retour, à gauche du titre. */
  retour?: { to: string, label: string }
  onglets?: CspTabItem<T>[]
  largeur?: 'wide' | 'full'
  /** Messages d'information en bandeau, au-dessus du titre (bandeau d'information DSFR, retour PO F3). */
  bandeaux?: string[]
  /** Line under the header of a page without tabs, when the page has several zones below it. */
  headerRule?: boolean
}>(), {
  sousTitre: undefined,
  fil: () => [],
  retour: undefined,
  onglets: undefined,
  largeur: 'wide',
  bandeaux: () => [],
})
const onglet = defineModel<T>('onglet')
const { flash } = useNav()

const ariane = computed<CspBreadcrumbItem[]>(() => [
  { label: 'Accueil', to: props.actif === 'accueil' && !props.fil.length ? undefined : '/accueil' },
  ...props.fil,
])
</script>

<template>
  <CspSidebarProvider :default-expanded="true">
    <div
      class="ats"
      :class="{ 'ats--sans-onglets': !onglets && !headerRule, 'ats--avec-encart': $slots['avant-onglets'] }"
    >
      <AtsSidebar :actif="actif" />
      <div class="ats__main">
        <p
          v-for="b in bandeaux"
          :key="b"
          class="ats__bandeau"
        >
          <CspIcon
            name="ri:information-fill"
            :size="20"
          />
          {{ b }}
        </p>
        <CspPageHeader
          :title="titre"
          :subtitle="sousTitre"
          :breadcrumb="ariane"
          :back-link="retour"
        >
          <template
            v-if="$slots.meta"
            #subtitle
          >
            <slot name="meta" />
          </template>
          <template
            v-if="$slots.actions"
            #actions
          >
            <div class="ats__actions">
              <slot name="actions" />
            </div>
          </template>
        </CspPageHeader>
        <div
          v-if="$slots['avant-onglets']"
          class="ats__avant-onglets"
        >
          <slot name="avant-onglets" />
        </div>
        <CspPageContainer
          v-if="onglets"
          v-model:active-tab="onglet"
          :tabs="onglets"
          :width="largeur"
        >
          <template #tab>
            <div class="ats__contenu">
              <slot />
            </div>
          </template>
        </CspPageContainer>
        <CspPageContainer
          v-else
          :width="largeur"
        >
          <div class="ats__contenu">
            <slot />
          </div>
        </CspPageContainer>
      </div>
      <div
        class="ats__flash-zone"
        aria-live="polite"
      >
        <p
          v-if="flash"
          class="ats__flash"
        >
          <CspIcon
            class="ats__flash-icone"
            name="ri:checkbox-circle-line"
            :size="16"
          />
          {{ flash }}
        </p>
      </div>
      <!-- Notifications du design system (succès de la publication, Alice, 03/12/2026) -->
      <CspToaster />
    </div>
  </CspSidebarProvider>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.ats :deep(.csp-page-header__main-row) {
  @include bp.below(bp.$md) {
    flex-direction: column;
    align-items: stretch;
  }
}

.ats :deep(.csp-page-header__actions) {
  @include bp.below(bp.$md) {
    flex-shrink: 1;
  }
}

// The compact header grid of `shared/entete.scss` also puts the actions below the subtitle on a phone.
.ats.ats :deep(.csp-page-header__main-row:has(.infos-entete)) {
  @include bp.below(bp.$md) {
    grid-template-columns: auto minmax(0, 1fr);

    .csp-page-header__subtitle {
      grid-area: 2 / 2;
    }

    .csp-page-header__actions {
      grid-area: 3 / 2;
      margin-top: var(--csp-space-3);
      padding-left: 0;
    }
  }
}

// Encart entre l'en-tête et les onglets (ex. « À faire » de la liste des offres).
.ats__avant-onglets {
  padding: 0 var(--csp-page-container-padding-inline) var(--csp-space-4);
}

// Un retour à la ligne (\n) dans le sous-titre est respecté.
.ats :deep(.csp-page-header__subtitle-text) {
  white-space: pre-line;
}

// Avec un encart sous l'en-tête, pas de filet entre les deux (demande d'Alice).
.ats--avec-encart :deep(.csp-page-header__main-row) {
  border-bottom: 0;
}

// Badges sans icône dans tout le prototype (demande d'Alice) : le libellé et la couleur suffisent.
.ats :deep(.badge > span:has(> .badge__icon)) {
  display: none;
}

// Sans onglets (page d'une offre, d'une fiche…), pas de filet sous l'en-tête.
.ats--sans-onglets :deep(.csp-page-header__main-row) {
  padding-bottom: 0;
  border-bottom: 0;
}

.ats {
  display: flex;
  height: 100vh;
  background: var(--background-default-grey);
  color: var(--text-default-grey);
}

.ats__main {
  position: relative;
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
  overflow-y: auto;
}

// Les libellés réservés aux lecteurs d'écran (position absolue) restent dans la zone qui défile :
// sinon ils allongent la page entière et la barre « Accéder à » fixe sort de l'écran.
.ats__main :deep(.csp-page-container) {
  position: relative;
}

.ats__bandeau {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  padding: var(--csp-space-3) var(--csp-space-8);
  background: var(--background-contrast-info);
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-info);

  & + & {
    padding-top: 0;
  }
}

.ats__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2);
}

.ats__contenu {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
  padding-bottom: var(--csp-space-12);
}

.ats__flash-zone {
  position: fixed;
  bottom: var(--csp-space-6);
  left: 50%;
  transform: translateX(-50%);
  z-index: var(--csp-z-toast, 50);
}

.ats__flash-icone {
  flex-shrink: 0;
  color: var(--text-default-success);
}

.ats__flash {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  padding: var(--csp-space-3) var(--csp-space-4);
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
  box-shadow: var(--csp-lifted-shadow);
  font-size: var(--csp-font-size-sm);
}
</style>
