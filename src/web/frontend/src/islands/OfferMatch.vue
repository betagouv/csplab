<script setup lang="ts">
import { computed } from 'vue'
import { matchPercent, selection, splitSkills } from './offerSelection'

const props = defineProps<{ skills: string }>()

const percent = computed(() => matchPercent(selection.profile, splitSkills(props.skills)))
</script>

<template>
  <p
    v-if="selection.profile.length > 0"
    class="fr-badge fr-badge--sm fr-badge--info fr-badge--no-icon fr-mb-2w"
  >
    Correspondance : {{ percent }}&nbsp;%
  </p>
</template>
