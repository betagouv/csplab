<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspSearchBar from '@/components/base/CspSearchBar/CspSearchBar.vue'
import CspTableToolbar from '@/components/base/CspTableToolbar/CspTableToolbar.vue'
import { useDisclosure } from '@/composables/ui/useDisclosure'
// eslint-disable-next-line no-restricted-imports -- proto : copie de la barre du vrai écran
import CandidaturesLayoutSwitch from '@/features/candidatures/components/CandidaturesLayoutSwitch.vue'
// eslint-disable-next-line no-restricted-imports -- proto : copie de la barre du vrai écran
import { useCandidaturesToolbar } from '@/features/candidatures/composables/useCandidaturesToolbar'
import { useFiltres } from './filtres'
import TiroirFiltres from './TiroirFiltres.vue'

// Copie de la barre de l'application (CandidaturesToolbar), avec le panneau de filtres complété. L'affichage des filtres
// actifs reste celui d'aujourd'hui, « Filtres (2) », en attendant le choix d'Alice (NOTES.md).
defineProps<{ organismeUuid: string, recrutementUuid: string }>()

const barre = useCandidaturesToolbar()
const route = useRoute()
const affichage = computed(() => route.meta.candidaturesLayout ?? 'kanban')
const { search, flushSearch, nombre, syncDraft } = useFiltres()
const tiroir = useDisclosure()
function ouvrir() {
  syncDraft()
  tiroir.open()
}
</script>

<template>
  <CspTableToolbar
    :bordered="false"
    :count="barre.count"
    :pending="barre.pending"
    :selection-count="barre.selectionCount"
    :selection-label="barre.selectionLabel"
  >
    <template #start>
      <CandidaturesLayoutSwitch
        :organisme-uuid="organismeUuid"
        :recrutement-uuid="recrutementUuid"
        :current="affichage"
      />
    </template>
    <template #selection-actions>
      <CspButton
        v-for="action in barre.selectionActions"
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
      @search="flushSearch()"
    />
    <CspButton
      :label="nombre ? `Filtres (${nombre})` : 'Filtres'"
      variant="tertiary"
      icon="ri:filter-line"
      is-icon-left
      @click="ouvrir"
    />
  </CspTableToolbar>
  <TiroirFiltres v-model:open="tiroir.isOpen.value" />
</template>
