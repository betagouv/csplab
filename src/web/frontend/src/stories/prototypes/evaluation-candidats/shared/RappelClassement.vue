<script setup lang="ts">
// Rappel du classement sur une carte du kanban (Alice, 08/12/2026) : rang dans la grille de sélection et total coloré.
// Tant que la présélection n'est pas complète : « À évaluer » ou « 3 / 5 notés ». Le rang est celui de tout le
// recrutement, comme dans la grille.
/* eslint-disable no-restricted-imports -- proto : liste des candidatures du recrutement, déjà chargée par le kanban */
import { useQuery } from '@pinia/colada'
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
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
// Refusé : il garde son rang (pastille grise) et affiche son avis non favorable.
const refusee = computed(() => ligne.value?.etape.categorie === 'REFUS')
const notes = computed(() => (ligne.value ? nbNotes(evaluationDe(ligne.value)) : 0))
const description = computed(() => {
  const p = place.value
  if (!p?.rang) {
    return ''
  }
  const rang = `${ordinal(p.rang)}${p.exAequo ? ' ex aequo' : ''} sur ${nombreEvalues(toutes.value)} candidatures évaluées, ${p.total} sur 15`
  return refusee.value ? `${rang}, avis non favorable` : rang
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
      :class="{ 'rappel-classement__rang--refusee': refusee }"
      aria-hidden="true"
    >{{ ordinal(place.rang) }}</span>
    <TotalNote
      :total="place?.total ?? null"
      :notes="notes"
      compact
      :aria-hidden="description ? 'true' : undefined"
    />
    <CspBadge
      v-if="refusee"
      label="Non favorable"
      type="error"
      variant="soft"
      size="sm"
      aria-hidden="true"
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

  &--refusee {
    background: var(--background-contrast-grey);
    color: var(--text-mention-grey);
  }
}
</style>
