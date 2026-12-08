<script setup lang="ts">
// Rappel du classement sur une carte du kanban (Alice, 08/12/2026) : rang dans la grille de sélection et total coloré.
// Tant que la présélection n'est pas complète : « À évaluer » ou « 3 / 5 notés ». Le rang est celui de tout le
// recrutement, comme dans la grille.
/* eslint-disable no-restricted-imports -- proto : liste des candidatures du recrutement, déjà chargée par le kanban */
import { useQuery } from '@pinia/colada'
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { candidatureListeQuery } from '@/features/candidatures/queries'
import { evaluationDe, nbNotes, nombreEvalues, ordinal, placesDe } from '../data/evaluations'
import TotalNote from './TotalNote.vue'

const props = defineProps<{ candidatureUuid: string }>()

const route = useRoute()
const liste = useQuery(() => candidatureListeQuery({
  organismeUuid: String(route.params.organismeUuid),
  recrutementUuid: String(route.params.recrutementUuid),
}))

const toutes = computed(() => liste.data.value?.results ?? [])
const ligne = computed(() => toutes.value.find(c => c.uuid === props.candidatureUuid))
const place = computed(() => placesDe(toutes.value).get(props.candidatureUuid))
const notes = computed(() => (ligne.value ? nbNotes(evaluationDe(ligne.value)) : 0))
const description = computed(() => {
  const p = place.value
  if (!p?.rang) {
    return ''
  }
  return `${ordinal(p.rang)}${p.exAequo ? ' ex aequo' : ''} sur ${nombreEvalues(toutes.value)} candidatures évaluées, ${p.total} sur 15`
})
</script>

<template>
  <p
    v-if="ligne"
    class="rappel-classement"
    :title="description || undefined"
  >
    <span
      v-if="place?.rang"
      class="rappel-classement__rang"
      aria-hidden="true"
    >{{ ordinal(place.rang) }}</span>
    <TotalNote
      :total="place?.total ?? null"
      :notes="notes"
      compact
      :aria-hidden="description ? 'true' : undefined"
    />
    <span
      v-if="description"
      class="sr-only"
    >Classement : {{ description }}</span>
  </p>
</template>

<style scoped lang="scss">
.rappel-classement {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  margin: 0.25rem 0 0;
}

.rappel-classement__rang {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 1.75rem;
  height: 1.375rem;
  padding: 0 0.375rem;
  border-radius: 0.75rem;
  background: var(--background-action-high-blue-france);
  color: var(--text-inverted-blue-france);
  font-size: 0.75rem;
  font-weight: 700;
}
</style>
