<script setup lang="ts">
// Champ de sélection à choix multiples (Alice, 08/12/2026, priorités légales cumulables) : le champ montre le premier
// choix, puis « +X » s'il y en a d'autres ; les choix se cochent dans une liste qui s'ouvre sous le champ.
// Le design system n'a pas de sélection multiple (voir NOTES.md) : assemblage de CspPopover et CspCheckboxGroup, avec
// l'apparence de CspSelect.
import { computed, useId } from 'vue'
import CspCheckboxGroup from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspPopover from '@/components/base/CspPopover/CspPopover.vue'

const props = withDefaults(defineProps<{
  label: string
  options: { value: string, label: string }[]
  hint?: string
  placeholder?: string
}>(), { hint: undefined, placeholder: 'Choisir' })

const model = defineModel<string[]>({ required: true })
const id = useId()

const premier = computed(() => props.options.find(o => o.value === model.value[0])?.label)
const autres = computed(() => model.value.length - 1)
const resume = computed(() => model.value.map(v => props.options.find(o => o.value === v)?.label).join(', '))
</script>

<template>
  <div class="selecteur-multiple">
    <label
      class="selecteur-multiple__label"
      :for="id"
    >
      {{ label }}
      <span
        v-if="hint"
        class="selecteur-multiple__hint"
      >{{ hint }}</span>
    </label>
    <CspPopover
      align="start"
      class="selecteur-multiple__liste"
    >
      <template #trigger>
        <button
          :id="id"
          type="button"
          class="selecteur-multiple__champ"
          :class="{ 'selecteur-multiple__champ--vide': !model.length }"
          :title="resume || undefined"
        >
          <span class="selecteur-multiple__valeur">{{ premier ?? placeholder }}</span>
          <span
            v-if="autres > 0"
            class="selecteur-multiple__plus"
            :aria-label="`et ${autres} autre${autres > 1 ? 's' : ''}`"
          >+{{ autres }}</span>
          <CspIcon
            class="selecteur-multiple__chevron"
            name="ri:arrow-down-s-line"
          />
        </button>
      </template>
      <CspCheckboxGroup
        v-model="model"
        :options="options"
        :aria-label="label"
        size="sm"
      />
    </CspPopover>
  </div>
</template>

<style scoped lang="scss">
.selecteur-multiple {
  display: flex;
  flex-direction: column;
}

.selecteur-multiple__label {
  display: flex;
  flex-direction: column;
  gap: var(--csp-field-hint-gap);
  margin-bottom: var(--csp-field-label-gap);
  color: var(--text-default-grey);
  font-size: 0.875rem;
  font-weight: 600;
}

.selecteur-multiple__hint {
  color: var(--text-mention-grey);
  font-size: 0.75rem;
  font-weight: 400;
}

.selecteur-multiple__champ {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  width: 100%;
  padding: 0.625em 0.875em;
  border: none;
  border-radius: var(--csp-field-radius);
  background-color: var(--csp-field-background);
  box-shadow: inset 0 0 0 1px var(--csp-field-border-color);
  color: var(--text-default-grey);
  font-size: 0.875rem;
  line-height: 1.25;
  text-align: start;
  cursor: pointer;

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }

  &--vide {
    color: var(--text-mention-grey);
  }
}

.selecteur-multiple__valeur {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.selecteur-multiple__plus {
  flex: 0 0 auto;
  padding: 0 0.375rem;
  border-radius: 0.75rem;
  background: var(--background-contrast-grey);
  color: var(--text-title-grey);
  font-size: 0.75rem;
  font-weight: 700;
}

.selecteur-multiple__chevron {
  flex: 0 0 auto;
  width: 1.125em;
  height: 1.125em;
  color: var(--text-mention-grey);
}

.selecteur-multiple__liste {
  min-width: var(--reka-popover-trigger-width);
}
</style>
