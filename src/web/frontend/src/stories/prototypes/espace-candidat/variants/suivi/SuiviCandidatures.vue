<script setup lang="ts">
import type { CategorieId } from '../../data/suiviMock'
import type { CspTabItem } from '@/components/base/CspTabs/CspTabs.vue'
import { computed, ref } from 'vue'
import CspBreadcrumb from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import CspEmptyState from '@/components/base/CspEmptyState/CspEmptyState.vue'
import CspFiltersDrawer from '@/components/base/CspFiltersDrawer/CspFiltersDrawer.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspTabs from '@/components/base/CspTabs/CspTabs.vue'
import CspTabsList from '@/components/base/CspTabs/CspTabsList.vue'
import CspTabsPanels from '@/components/base/CspTabs/CspTabsPanels.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'
import { categories, opportunites } from '../../data/suiviMock'
import CarteOpportunite from '../../shared/suivi/CarteOpportunite.vue'
import EncartConversations from '../../shared/suivi/EncartConversations.vue'
import EnTeteCandidat from '../../shared/suivi/EnTeteCandidat.vue'
import MenuBasMobile from '../../shared/suivi/MenuBasMobile.vue'

const TITRE = 'Suivi des opportunités'

function dansCategorie(id: CategorieId) {
  const statuts = categories.find(c => c.id === id)?.statuts ?? []
  return opportunites.filter(o => statuts.includes(o.statut))
}

// Les compteurs des onglets restent les totaux, même quand la vue est filtrée, comme dans « Mes offres d'emploi ».
const onglets: CspTabItem<CategorieId>[] = categories.map(c => ({
  value: c.id,
  label: `${c.label} (${dansCategorie(c.id).length})`,
}))
const onglet = ref<CategorieId>('toutes')

type Tri = 'recentes' | 'non_lues'
const TRIS: { value: Tri, label: string }[] = [
  { value: 'recentes', label: 'Les plus récentes' },
  { value: 'non_lues', label: 'Conversations non lues' },
]
const tri = ref<Tri>('recentes')

const filtresOuverts = ref(false)
const nonLuesChoisi = ref(false)
const nonLuesSeulement = ref(false)

function ouvrirFiltres() {
  nonLuesChoisi.value = nonLuesSeulement.value
  filtresOuverts.value = true
}

function appliquerFiltres() {
  nonLuesSeulement.value = nonLuesChoisi.value
  filtresOuverts.value = false
}

function reinitialiserFiltres() {
  nonLuesChoisi.value = false
  appliquerFiltres()
}

const totalNonLues = dansCategorie('toutes').reduce((total, o) => total + o.conversationsNonLues, 0)

function voirNonLues() {
  onglet.value = 'toutes'
  nonLuesSeulement.value = true
}

// Les données sont déjà rangées de la plus récente à la plus ancienne.
const resultats = computed(() => {
  const liste = dansCategorie(onglet.value).filter(o => !nonLuesSeulement.value || o.conversationsNonLues > 0)
  return tri.value === 'non_lues'
    ? liste.sort((a, b) => Number(b.conversationsNonLues > 0) - Number(a.conversationsNonLues > 0))
    : liste
})

const total = computed(() => `${resultats.value.length} ${resultats.value.length > 1 ? 'opportunités' : 'opportunité'}`)
</script>

<template>
  <div class="suivi">
    <EnTeteCandidat />

    <main class="suivi__contenu">
      <CspBreadcrumb
        class="suivi__fil"
        :items="[{ label: 'Accueil', to: '/' }, { label: TITRE }]"
      />
      <div class="suivi__titre-ligne">
        <h1 class="suivi__titre">
          {{ TITRE }}
        </h1>
        <CspButton
          class="suivi__trouver"
          variant="tertiary"
          size="lg"
          label="Trouver une offre"
        />
      </div>
      <p class="suivi__intro">
        Suivez l’avancement de vos candidatures en temps réel, triez les offres qui vous intéressent et échangez avec les recruteurs.
      </p>

      <EncartConversations
        class="suivi__encart"
        :total="totalNonLues"
        @choisir="voirNonLues"
      />

      <CspTabs
        v-model="onglet"
        class="suivi__onglets"
      >
        <CspTabsList
          class="suivi__liste-onglets"
          :tabs="onglets"
        />
        <CspTabsPanels :tabs="onglets">
          <div class="suivi__resultats">
            <div class="suivi__outils">
              <p
                class="suivi__total"
                aria-live="polite"
              >
                {{ total }}
              </p>
              <CspSelect
                v-model="tri"
                class="suivi__tri"
                label="Trier par"
                size="sm"
                :options="TRIS"
              />
              <CspButton
                variant="tertiary"
                size="sm"
                icon="ri:filter-line"
                is-icon-left
                :label="nonLuesSeulement ? 'Filtres (1)' : 'Filtres'"
                @click="ouvrirFiltres"
              />
            </div>

            <div
              v-if="nonLuesSeulement"
              class="suivi__vue-filtree"
            >
              <span class="suivi__vue-filtree-label">Vue filtrée :</span>
              <CspTag
                variant="dismissible"
                size="sm"
                label="Conversations non lues"
                dismiss-label="Retirer le filtre Conversations non lues"
                @dismiss="reinitialiserFiltres"
              />
            </div>

            <CspEmptyState
              v-if="resultats.length === 0"
              icon="ri:briefcase-line"
              :title="nonLuesSeulement ? 'Aucune conversation non lue dans cet onglet' : 'Rien à afficher ici pour le moment'"
            />
            <CarteOpportunite
              v-for="opportunite in resultats"
              :key="opportunite.id"
              :opportunite="opportunite"
            />
          </div>
        </CspTabsPanels>
      </CspTabs>
    </main>

    <MenuBasMobile />

    <CspFiltersDrawer
      v-model:open="filtresOuverts"
      :can-reset="nonLuesChoisi || nonLuesSeulement"
      @apply="appliquerFiltres"
      @reset="reinitialiserFiltres"
    >
      <CspCheckbox
        v-model="nonLuesChoisi"
        label="Avec une conversation non lue"
      />
    </CspFiltersDrawer>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.suivi {
  min-height: 100vh;
  background-color: var(--background-default-grey);
}

.suivi__contenu {
  // Le bas laisse la dernière carte défiler au-dessus du menu flottant.
  padding: var(--csp-space-4) var(--csp-space-4) 7rem;
}

.suivi .suivi__fil {
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
}

.suivi__titre-ligne {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--csp-space-4);
  margin-top: var(--csp-space-4);
}

.suivi__titre {
  margin: 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 2.25rem;
  color: var(--text-title-grey);
}

.suivi__trouver {
  display: none;
}

.suivi__intro {
  margin: var(--csp-space-1) 0 0;
  font-size: var(--csp-font-size-md);
  line-height: 1.5rem;
  color: var(--text-mention-grey);
}

.suivi__encart {
  margin-top: var(--csp-space-6);
}

.suivi__onglets {
  margin-top: var(--csp-space-6);
}

// Téléphone : les onglets défilent jusqu'aux bords de l'écran.
.suivi__liste-onglets {
  margin: 0 calc(-1 * var(--csp-space-4));
}

.suivi__resultats {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  padding-top: var(--csp-space-4);
}

.suivi__outils {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2);
}

.suivi__total {
  flex-basis: 100%;
  margin: 0;
  font-size: var(--csp-font-size-base);
  line-height: 1.5rem;
  color: var(--text-default-grey);
}

.suivi__outils .suivi__tri {
  flex: 1;
  flex-direction: row;
  align-items: center;
  gap: var(--csp-space-2);

  :deep(.csp-select-group__label) {
    flex-shrink: 0;
    margin: 0;
    font-weight: var(--csp-font-weight-regular);
  }
}

.suivi__vue-filtree {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2);
}

.suivi__vue-filtree-label {
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

@include bp.from(bp.$md) {
  .suivi__contenu {
    max-width: 79rem;
    margin: 0 auto;
    padding: var(--csp-space-6) var(--csp-space-8);
  }

  .suivi__titre-ligne {
    margin-top: var(--csp-space-1);
  }

  .suivi__titre {
    font-size: 2rem;
    line-height: 2.5rem;
  }

  .suivi .suivi__trouver {
    display: inline-flex;
  }

  .suivi__intro {
    font-size: var(--csp-font-size-base);
  }

  .suivi__liste-onglets {
    margin: 0;
  }

  .suivi__resultats {
    gap: var(--csp-space-3);
  }

  .suivi__total {
    flex: 1;
  }

  .suivi__outils .suivi__tri {
    flex: 0 0 auto;

    :deep(.csp-select) {
      width: 13rem;
    }
  }
}
</style>
