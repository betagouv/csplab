<script setup lang="ts">
import type { CategorieId, Opportunite } from '../../data/suiviMock'
import { computed, ref } from 'vue'
import CspBreadcrumb from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import CspEmptyState from '@/components/base/CspEmptyState/CspEmptyState.vue'
import CspFiltersDrawer from '@/components/base/CspFiltersDrawer/CspFiltersDrawer.vue'
import { categories, opportunites } from '../../data/suiviMock'
import CarteOpportunite from '../../shared/suivi/CarteOpportunite.vue'
import CategoriesSuivi from '../../shared/suivi/CategoriesSuivi.vue'
import EnTeteCandidat from '../../shared/suivi/EnTeteCandidat.vue'
import MenuBasMobile from '../../shared/suivi/MenuBasMobile.vue'

const props = withDefaults(defineProps<{
  // A « liste-unique » : offres sauvegardées et candidatures ensemble.
  // B « messages-en-tete » : candidatures seules, celles qui ont un nouveau message en premier.
  option?: 'liste-unique' | 'messages-en-tete'
}>(), {
  option: 'liste-unique',
})

const textes = computed(() => props.option === 'liste-unique'
  ? {
      titre: 'Suivi des opportunités',
      intro: 'Suivez l’avancement de vos candidatures en temps réel, triez les offres qui vous intéressent et échangez avec les recruteurs.',
      nom: 'opportunité',
    }
  : {
      titre: 'Suivi des candidatures',
      intro: 'Suivez l’avancement de vos candidatures en temps réel et échangez avec les recruteurs.',
      nom: 'candidature',
    })

const perimetre = computed(() => props.option === 'liste-unique'
  ? opportunites
  : opportunites.filter(o => o.statut !== 'sauvegardee'))

const categoriesAffichees = computed(() => categories
  .filter(c => props.option === 'liste-unique' || c.id !== 'sauvegardees')
  .map(c => ({
    id: c.id,
    label: c.label,
    total: perimetre.value.filter(o => c.statuts.includes(o.statut)).length,
  })))

const categorie = ref<CategorieId>('toutes')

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

const resultats = computed(() => {
  const statuts = categories.find(c => c.id === categorie.value)?.statuts ?? []
  return perimetre.value.filter(o =>
    statuts.includes(o.statut) && (!nonLuesSeulement.value || o.conversationsNonLues > 0),
  )
})

const groupes = computed<{ titre: string | null, cartes: Opportunite[] }[]>(() => {
  if (props.option === 'liste-unique') {
    return [{ titre: null, cartes: resultats.value }]
  }
  const avecMessage = resultats.value.filter(o => o.conversationsNonLues > 0)
  const autres = resultats.value.filter(o => o.conversationsNonLues === 0)
  if (avecMessage.length === 0) {
    return [{ titre: null, cartes: autres }]
  }
  return [
    { titre: 'Nouveaux messages', cartes: avecMessage },
    { titre: 'Autres candidatures', cartes: autres },
  ].filter(g => g.cartes.length > 0)
})

const total = computed(() => `${resultats.value.length} ${textes.value.nom}${resultats.value.length > 1 ? 's' : ''}`)
</script>

<template>
  <div class="suivi">
    <EnTeteCandidat />

    <main class="suivi__contenu">
      <div class="suivi__titres">
        <CspBreadcrumb
          class="suivi__fil"
          :items="[{ label: 'Accueil', to: '/' }, { label: textes.titre }]"
        />
        <div class="suivi__titre-ligne">
          <h1 class="suivi__titre">
            {{ textes.titre }}
          </h1>
          <CspButton
            class="suivi__trouver"
            variant="tertiary"
            size="lg"
            label="Trouver une offre"
          />
        </div>
        <p class="suivi__intro">
          {{ textes.intro }}
        </p>
      </div>

      <div class="suivi__corps">
        <CategoriesSuivi
          v-model="categorie"
          :categories="categoriesAffichees"
        />

        <div class="suivi__resultats">
          <div class="suivi__outils">
            <p
              class="suivi__total"
              aria-live="polite"
            >
              {{ total }}
            </p>
            <CspButton
              :class="{ 'suivi__filtres--actifs': nonLuesSeulement }"
              variant="tertiary"
              size="sm"
              icon="ri:filter-line"
              is-icon-left
              :label="nonLuesSeulement ? 'Filtres (1)' : 'Filtres'"
              @click="ouvrirFiltres"
            />
          </div>

          <CspEmptyState
            v-if="resultats.length === 0"
            icon="ri:briefcase-line"
            title="Rien à afficher ici pour le moment"
          />

          <section
            v-for="groupe in groupes"
            v-else
            :key="groupe.titre ?? 'toutes'"
            class="suivi__groupe"
          >
            <h2
              v-if="groupe.titre"
              class="suivi__groupe-titre"
            >
              {{ groupe.titre }} ({{ groupe.cartes.length }})
            </h2>
            <CarteOpportunite
              v-for="opportunite in groupe.cartes"
              :key="opportunite.id"
              :opportunite="opportunite"
            />
          </section>
        </div>
      </div>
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

.suivi__trouver,
.suivi__outils {
  display: none;
}

.suivi__intro {
  margin: var(--csp-space-1) 0 0;
  font-size: var(--csp-font-size-md);
  line-height: 1.5rem;
  color: var(--text-mention-grey);
}

.suivi__corps {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin-top: 2.25rem;
}

.suivi__resultats {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
  min-width: 0;
}

.suivi__groupe {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.suivi__groupe-titre {
  margin: 0;
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.75rem;
  color: var(--text-title-grey);
}

.suivi__total {
  margin: 0;
  font-size: var(--csp-font-size-base);
  line-height: 1.5rem;
  color: var(--text-default-grey);
}

.suivi .suivi__filtres--actifs {
  background-color: var(--background-contrast-grey);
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

  .suivi__corps {
    flex-direction: row;
    gap: var(--csp-space-8);
    margin-top: var(--csp-space-10);
  }

  .suivi__resultats {
    flex: 1;
    gap: var(--csp-space-3);
  }

  .suivi__outils {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    height: 3rem;
  }

  .suivi__groupe {
    gap: var(--csp-space-3);
  }

  .suivi__groupe + .suivi__groupe {
    margin-top: var(--csp-space-5);
  }
}
</style>
