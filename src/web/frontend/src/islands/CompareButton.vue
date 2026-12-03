<script setup lang="ts">
import { computed } from 'vue'
import { addToComparison, isCompared, removeFromComparison, splitSkills } from './offerSelection'

const props = defineProps<{
  offerId: number
  offerTitle: string
  employer: string
  place: string
  skills: string
}>()

const pressed = computed(() => isCompared(props.offerId))

function toggle(): void {
  if (pressed.value) {
    removeFromComparison(props.offerId)
    return
  }
  addToComparison({
    id: props.offerId,
    title: props.offerTitle,
    employer: props.employer,
    place: props.place,
    skills: splitSkills(props.skills),
  })
}
</script>

<template>
  <button
    :id="`compare-${offerId}`"
    type="button"
    class="fr-btn fr-btn--tertiary-no-outline fr-btn--sm fr-btn--icon-left csplab-offer__action"
    :class="pressed ? 'fr-icon-checkbox-circle-fill' : 'fr-icon-add-circle-line'"
    :aria-pressed="pressed"
    @click="toggle"
  >
    Comparer<span class="fr-sr-only"> : {{ offerTitle }}</span>
  </button>
</template>
