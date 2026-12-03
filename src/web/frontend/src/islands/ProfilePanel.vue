<script setup lang="ts">
import { selection, setSkill, skillLabels } from './offerSelection'

function onChange(event: Event): void {
  const input = event.target as HTMLInputElement
  setSkill(input.value, input.checked)
}
</script>

<template>
  <fieldset
    id="profile-form"
    class="fr-fieldset fr-mb-0"
    aria-labelledby="profile-skills-legend"
  >
    <legend
      id="profile-skills-legend"
      class="fr-fieldset__legend"
    >
      Mes compétences
      <span class="fr-hint-text">Cochez vos compétences pour voir la correspondance de chaque offre.</span>
    </legend>
    <div
      v-for="(label, slug) in skillLabels"
      :key="slug"
      class="fr-fieldset__element"
    >
      <div class="fr-checkbox-group fr-checkbox-group--sm">
        <input
          :id="`skill-${slug}`"
          type="checkbox"
          name="competence"
          :value="slug"
          :checked="selection.profile.includes(slug)"
          @change="onChange"
        >
        <label
          class="fr-label"
          :for="`skill-${slug}`"
        >{{ label }}</label>
      </div>
    </div>
  </fieldset>
</template>
