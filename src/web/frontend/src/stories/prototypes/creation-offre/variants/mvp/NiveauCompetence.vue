<script setup lang="ts">
import { computed } from 'vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import { NIVEAUX_COMPETENCE } from './store'

const props = withDefaults(defineProps<{
  competence: string
  mode?: 'segmented' | 'buttons'
}>(), {
  mode: 'segmented',
})

const niveau = defineModel<number | undefined>()

const SEGMENTED_OPTIONS = [
  { value: 'none', label: 'Aucun' },
  ...NIVEAUX_COMPETENCE.map(n => ({ value: String(n.value), label: String(n.value) })),
]

const segmentedValue = computed({
  get: () => (niveau.value ? String(niveau.value) : 'none'),
  set: (v: string) => {
    niveau.value = v === 'none' ? undefined : Number(v)
  },
})
</script>

<template>
  <CspSegmentedControl
    v-if="props.mode === 'segmented'"
    v-model="segmentedValue"
    :options="SEGMENTED_OPTIONS"
    :legend="`Niveau attendu pour « ${competence} »`"
    hide-legend
    size="sm"
  />
  <span
    v-else
    class="niveau"
    role="group"
    :aria-label="`Niveau attendu pour « ${competence} »`"
  >
    <button
      v-for="n in NIVEAUX_COMPETENCE"
      :key="n.value"
      type="button"
      class="niveau__choix"
      :class="{ 'niveau__choix--actif': niveau === n.value }"
      :aria-pressed="niveau === n.value"
      :title="`${n.value} · ${n.label}`"
      :aria-label="`${n.value} · ${n.label}`"
      @click="niveau = niveau === n.value ? undefined : n.value"
    >
      {{ n.value }}
    </button>
  </span>
</template>

<style scoped lang="scss">
.niveau {
  display: inline-flex;
  flex-shrink: 0;
  align-items: center;
  gap: var(--csp-space-1);
}

.niveau__choix {
  display: inline-grid;
  place-items: center;
  width: 1.5rem;
  height: 1.5rem;
  padding: 0;
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
  font: inherit;
  font-size: var(--csp-font-size-xs);
  font-variant-numeric: tabular-nums;
  color: var(--text-default-grey);
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }

  &--actif {
    border-color: var(--border-action-high-blue-france);
    background: var(--background-action-high-blue-france);
    font-weight: var(--csp-font-weight-bold);
    color: var(--text-inverted-blue-france);

    &:hover {
      background: var(--background-action-high-blue-france-hover);
    }
  }
}
</style>
