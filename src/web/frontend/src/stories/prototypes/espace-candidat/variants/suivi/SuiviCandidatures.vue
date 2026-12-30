<script setup lang="ts">
import type { CategorieId, Opportunite } from '../../data/suiviMock'
import type { CspTabItem } from '@/components/base/CspTabs/CspTabs.vue'
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'
import CspEmptyState from '@/components/base/CspEmptyState/CspEmptyState.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspTabs from '@/components/base/CspTabs/CspTabs.vue'
import CspTabsList from '@/components/base/CspTabs/CspTabsList.vue'
import CspTabsPanels from '@/components/base/CspTabs/CspTabsPanels.vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'
import { categories, nbNonLues, opportunites } from '../../data/suiviMock'
import EnTetePage from '../../shared/EnTetePage.vue'
import CarteOpportunite from '../../shared/suivi/CarteOpportunite.vue'
import EncartConversations from '../../shared/suivi/EncartConversations.vue'

const emit = defineEmits<{ ouvrir: [id: string, onglet: 'offre' | 'messages'] }>()

const TITRE = 'Suivi des opportunités'
// « Trouver une offre » sur ordinateur ; sur téléphone, la recherche est dans le menu du bas.
const ordinateur = useMediaQuery('(width >= 48em)')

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
// Filtre « Conversations non lues » du téléphone (Alice, 30/12/2026).
const seulementNonLues = ref(false)

// Sur téléphone, l'encart applique le filtre « Conversations non lues » ; sur ordinateur, il trie
// la liste par non lues (Alice, 30/12/2026).
function voirNonLues() {
  onglet.value = 'toutes'
  seulementNonLues.value = !ordinateur.value
  tri.value = ordinateur.value ? 'non_lues' : 'recentes'
}

const parDate = (a: Opportunite, b: Opportunite) => b.derniereActivite.getTime() - a.derniereActivite.getTime()
const nonLue = (o: Opportunite) => Number(nbNonLues(o) > 0)

const resultats = computed(() => {
  const liste = dansCategorie(onglet.value).filter(o => !seulementNonLues.value || nbNonLues(o) > 0)
  return liste.sort((a, b) => tri.value === 'non_lues' ? nonLue(b) - nonLue(a) || parDate(a, b) : parDate(a, b))
})

// Téléphone (Alice, 30/12/2026) : pas d'onglets ni de puces ; un bouton « Filtrer », sans filtre par
// défaut et liste triée par date, ouvre le choix Sauvegardées, Envoyées, etc. L'encart des
// conversations non lues reste la redirection vers les non lues.
const nbAvecNonLues = computed(() => dansCategorie('toutes').filter(o => nbNonLues(o) > 0).length)
const filtreActif = computed(() => onglet.value !== 'toutes' || seulementNonLues.value)
const menuFiltre = computed(() => [{
  items: [
    ...onglets.value.map(o => ({
      label: o.label,
      icon: !seulementNonLues.value && onglet.value === o.value ? 'ri:check-line' : undefined,
      onSelect: () => {
        onglet.value = o.value
        seulementNonLues.value = false
        tri.value = 'recentes'
      },
    })),
    {
      label: `Conversations non lues (${nbAvecNonLues.value})`,
      icon: seulementNonLues.value ? 'ri:check-line' : undefined,
      onSelect: () => {
        onglet.value = 'toutes'
        seulementNonLues.value = true
        tri.value = 'recentes'
      },
    },
  ],
}])

const total = computed(() => `${resultats.value.length} ${resultats.value.length > 1 ? 'opportunités' : 'opportunité'}`)
</script>

<template>
  <div class="suivi">
    <!-- Le suivi des opportunités est l'accueil de l'espace candidat : pas de fil d'Ariane (Alice, 19/12/2026). -->
    <EnTetePage
      :titre="TITRE"
      :introduction="ordinateur ? 'Suivez l’avancement de vos candidatures en temps réel, triez les offres qui vous intéressent et échangez avec les recruteurs.' : undefined"
      :action="ordinateur ? 'Trouver une offre' : undefined"
    />

    <EncartConversations
      class="suivi__encart"
      :total="totalNonLues"
      @choisir="voirNonLues"
    />

    <template v-if="!ordinateur">
      <div class="suivi__resultats">
        <div class="suivi__ligne">
          <p
            class="suivi__total"
            aria-live="polite"
          >
            {{ total }}
          </p>
          <CspDropdownMenu
            :sections="menuFiltre"
            side="bottom"
            align="end"
          >
            <template #trigger>
              <CspButton
                variant="tertiary-no-outline"
                size="sm"
                icon="ri:filter-3-line"
                is-icon-left
                :label="filtreActif ? 'Filtrer (1)' : 'Filtrer'"
              />
            </template>
          </CspDropdownMenu>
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
    </template>

    <CspTabs
      v-if="ordinateur"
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

@include bp.below(bp.$md) {
  .suivi {
    display: flex;
    flex-direction: column;
  }
}

.suivi__ligne {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--csp-space-2);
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
