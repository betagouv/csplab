<script setup lang="ts">
// Copie du sélecteur d'affichage de l'application (CandidaturesLayoutSwitch), avec « Grille » en plus (variante A1).
import type { CspSegmentedControlOption } from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import { CANDIDATURES_LAYOUT_ROUTE_NAMES } from '@/router/names'

type Affichage = 'kanban' | 'liste' | 'grille'

const props = defineProps<{
  organismeUuid: string
  recrutementUuid: string
  current: string
}>()

const router = useRouter()

const OPTIONS: CspSegmentedControlOption<Affichage>[] = [
  { value: 'kanban', label: 'Kanban', icon: 'ri:table-line' },
  { value: 'liste', label: 'Liste', icon: 'ri:list-unordered' },
  { value: 'grille', label: 'Grille', icon: 'ri:grid-line' },
]

const affichage = computed({
  get: () => props.current as Affichage,
  set: (value) => {
    if (value === props.current) {
      return
    }
    void router.push({
      name: (CANDIDATURES_LAYOUT_ROUTE_NAMES as Record<string, string>)[value],
      params: { organismeUuid: props.organismeUuid, recrutementUuid: props.recrutementUuid },
    })
  },
})
</script>

<template>
  <CspSegmentedControl
    v-model="affichage"
    :options="OPTIONS"
    legend="Affichage des candidatures"
    hide-legend
    size="sm"
  />
</template>
