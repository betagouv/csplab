<script setup lang="ts">
// Total sur 15 d'une présélection, aux couleurs de la grille du ministère de la Culture : 5-8 orange, 9-11 jaune,
// 12-15 vert. Tant que les critères ne sont pas tous notés : « 3 / 5 notés ».
import { computed } from 'vue'
import { niveau } from '../data/evaluations'

const props = defineProps<{ total: number | null, notes?: number, compact?: boolean }>()

const n = computed(() => niveau(props.total))
const libelle = computed(() => ({ bon: 'conforme', moyen: 'moyen', faible: 'insuffisant' })[n.value ?? 'faible'])
</script>

<template>
  <span
    v-if="total !== null"
    class="total-note"
    :class="[`total-note--${n}`, { 'total-note--compact': compact }]"
  >
    <strong>{{ total }}</strong>&nbsp;/&nbsp;15
    <span class="sr-only">, niveau {{ libelle }}</span>
  </span>
  <span
    v-else
    class="total-note total-note--vide"
    :class="{ 'total-note--compact': compact }"
  >
    {{ notes ? `${notes} / 5 notés` : 'À évaluer' }}
  </span>
</template>

<style scoped lang="scss">
.total-note {
  display: inline-flex;
  align-items: baseline;
  padding: 0.125rem 0.5rem;
  border-radius: 0.25rem;
  font-size: 0.875rem;
  line-height: 1.5rem;
  white-space: nowrap;

  strong {
    font-size: 1rem;
  }

  &--bon {
    background: var(--background-contrast-green-emeraude);
    color: var(--text-label-green-emeraude);
  }

  &--moyen {
    background: var(--background-contrast-yellow-tournesol);
    color: var(--text-label-yellow-tournesol);
  }

  &--faible {
    background: var(--background-contrast-orange-terre-battue);
    color: var(--text-label-orange-terre-battue);
  }

  &--compact {
    padding: 0 0.375rem;
    font-size: 0.75rem;
    line-height: 1.375rem;

    strong {
      font-size: 0.8125rem;
    }
  }

  &--vide {
    color: var(--text-mention-grey);
    font-style: italic;
  }
}
</style>
