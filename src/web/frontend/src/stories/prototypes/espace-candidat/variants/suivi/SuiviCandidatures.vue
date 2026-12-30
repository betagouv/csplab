<script setup lang="ts">
import type { CategorieId, Opportunite } from '../../data/suiviMock'
import type { CspTabItem } from '@/components/base/CspTabs/CspTabs.vue'
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspEmptyState from '@/components/base/CspEmptyState/CspEmptyState.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspTabs from '@/components/base/CspTabs/CspTabs.vue'
import CspTabsList from '@/components/base/CspTabs/CspTabsList.vue'
import CspTabsPanels from '@/components/base/CspTabs/CspTabsPanels.vue'
import { categories, nbNonLues, opportunites } from '../../data/suiviMock'
import CarteOpportunite from '../../shared/suivi/CarteOpportunite.vue'
import EncartConversations from '../../shared/suivi/EncartConversations.vue'

const emit = defineEmits<{ ouvrir: [id: string, onglet: 'offre' | 'messages'] }>()

const TITRE = 'Suivi des opportunités'

function dansCategorie(id: CategorieId) {
  const statuts = categories.find(c => c.id === id)?.statuts ?? []
  return opportunites.filter(o => statuts.includes(o.statut))
}

// Les compteurs des onglets restent les totaux, même quand la vue est filtrée, comme dans « Mes offres d'emploi ».
const onglets = computed<CspTabItem<CategorieId>[]>(() => categories.map(c => ({
  value: c.id,
  label: `${c.label} (${dansCategorie(c.id).length})`,
})))
const onglet = ref<CategorieId>('toutes')

type Tri = 'recentes' | 'non_lues'
const TRIS: { value: Tri, label: string }[] = [
  { value: 'recentes', label: 'Dernière activité' },
  { value: 'non_lues', label: 'Conversations non lues' },
]
const tri = ref<Tri>('recentes')

const totalNonLues = computed(() => dansCategorie('toutes').reduce((total, o) => total + nbNonLues(o), 0))

// L'encart trie la liste par conversations non lues, au lieu d'une vue filtrée qui n'existe pas
// dans l'application, faute de filtres (Alice, 30/12/2026).
function voirNonLues() {
  onglet.value = 'toutes'
  tri.value = 'non_lues'
}

const parDate = (a: Opportunite, b: Opportunite) => b.derniereActivite.getTime() - a.derniereActivite.getTime()
const nonLue = (o: Opportunite) => Number(nbNonLues(o) > 0)

const resultats = computed(() => {
  const liste = dansCategorie(onglet.value)
  return liste.sort((a, b) => tri.value === 'non_lues' ? nonLue(b) - nonLue(a) || parDate(a, b) : parDate(a, b))
})

const total = computed(() => `${resultats.value.length} ${resultats.value.length > 1 ? 'opportunités' : 'opportunité'}`)
</script>

<template>
  <div class="suivi">
    <!-- Le suivi des opportunités est l'accueil de l'espace candidat : pas de fil d'Ariane (Alice, 19/12/2026). -->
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
          </div>

          <CspEmptyState
            v-if="resultats.length === 0"
            icon="ri:briefcase-line"
            title="Rien à afficher ici pour le moment"
          />
          <CarteOpportunite
            v-for="opportunite in resultats"
            :key="opportunite.id"
            :opportunite="opportunite"
            @ouvrir="onglet => emit('ouvrir', opportunite.id, onglet)"
          />
        </div>
      </CspTabsPanels>
    </CspTabs>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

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

@include bp.from(bp.$md) {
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
