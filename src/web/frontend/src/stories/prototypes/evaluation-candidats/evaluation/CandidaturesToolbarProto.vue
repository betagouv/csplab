<script setup lang="ts">
/* eslint-disable no-restricted-imports -- proto : reprend les briques de l'écran des candidatures de l'application */
// Copie de la barre de l'application (CandidaturesToolbar), avec le sélecteur à trois affichages du proto.
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspSearchBar from '@/components/base/CspSearchBar/CspSearchBar.vue'
import CspTableToolbar from '@/components/base/CspTableToolbar/CspTableToolbar.vue'
import { useDisclosure } from '@/composables/ui/useDisclosure'
import CandidaturesFiltersDrawer from '@/features/candidatures/components/CandidaturesFiltersDrawer.vue'
import { useCandidaturesFilters } from '@/features/candidatures/composables/useCandidaturesFilters'
import { useCandidaturesToolbar } from '@/features/candidatures/composables/useCandidaturesToolbar'
import CandidaturesLayoutSwitch from './AffichageCandidatures.vue'

// `affichages` : false dans l'onglet « Grille de sélection » (A1 bis), où il n'y a pas de Kanban ni de Liste.
withDefaults(defineProps<{
  organismeUuid: string
  recrutementUuid: string
  affichages?: boolean
}>(), { affichages: true })

const toolbar = useCandidaturesToolbar()

const route = useRoute()
const currentLayout = computed(() => route.meta.candidaturesLayout ?? 'kanban')

const filters = useCandidaturesFilters()

const {
  draft: filtersDraft,
  canReset: canResetFilters,
  search,
  activeFiltersCount,
  etapeOptions,
} = filters

const {
  isOpen: isFiltersDrawerOpen,
  open: openFiltersDrawer,
  close: closeFiltersDrawer,
} = useDisclosure()

function openFilters() {
  filters.syncDraft()
  openFiltersDrawer()
}

function applyFilters() {
  filters.apply()
  closeFiltersDrawer()
}
</script>

<template>
  <CspTableToolbar
    :bordered="false"
    :count="toolbar.count"
    :pending="toolbar.pending"
    :selection-count="toolbar.selectionCount"
    :selection-label="toolbar.selectionLabel"
  >
    <template
      v-if="affichages"
      #start
    >
      <CandidaturesLayoutSwitch
        :organisme-uuid="organismeUuid"
        :recrutement-uuid="recrutementUuid"
        :current="currentLayout"
      />
    </template>
    <template #selection-actions>
      <CspButton
        v-for="action in toolbar.selectionActions"
        :key="action.label"
        :label="action.label"
        :icon="action.icon"
        variant="secondary"
        @click="action.onClick"
      />
    </template>
    <CspSearchBar
      v-model="search"
      mode="live"
      label="Rechercher un candidat"
      hide-label
      placeholder="Rechercher un candidat…"
      @search="filters.flushSearch()"
    />
    <CspButton
      :label="activeFiltersCount ? `Filtres (${activeFiltersCount})` : 'Filtres'"
      variant="tertiary"
      icon="ri:filter-line"
      is-icon-left
      @click="openFilters"
    />
  </CspTableToolbar>
  <CandidaturesFiltersDrawer
    v-model:open="isFiltersDrawerOpen"
    v-model:etapes="filtersDraft.etapes"
    :etape-options="etapeOptions"
    :can-reset="canResetFilters"
    @apply="applyFilters"
    @reset="filters.reset"
  />
</template>
