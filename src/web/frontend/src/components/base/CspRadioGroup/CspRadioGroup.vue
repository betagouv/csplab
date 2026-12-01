<script setup lang="ts" generic="T extends string = string">
import type { CspRadioSize } from '@/components/base/CspRadio/CspRadio.vue'
import { RadioGroupRoot } from 'reka-ui'
import { useId } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspRadio from '@/components/base/CspRadio/CspRadio.vue'

export interface CspRadioGroupOption<V extends string = string> {
  value: V
  label: string
  hint?: string
  disabled?: boolean
}

export interface CspRadioGroupProps<V extends string = string> {
  options: CspRadioGroupOption<V>[]
  label?: string
  name?: string
  disabled?: boolean
  size?: CspRadioSize
  error?: boolean
  errorMessage?: string
  columns?: number
}

const props = withDefaults(defineProps<CspRadioGroupProps<NoInfer<T>>>(), {
  label: undefined,
  name: undefined,
  disabled: false,
  size: 'md',
  error: false,
  errorMessage: undefined,
  columns: 1,
})

defineSlots<{
  option?: (props: { option: CspRadioGroupOption<T> }) => unknown
}>()

const messagesId = useId()

const model = defineModel<T>({ required: true })

function updateModel(val: unknown): void {
  const option = props.options.find(({ value }) => value === val)
  if (option) {
    model.value = option.value
  }
}
</script>

<template>
  <RadioGroupRoot
    :aria-describedby="messagesId"
    :model-value="model"
    as="fieldset"
    class="csp-radio-group"
    :class="{ 'csp-radio-group--disabled': disabled, 'csp-radio-group--error': error }"
    :name="name"
    :disabled="disabled"
    orientation="vertical"
    @update:model-value="updateModel"
  >
    <legend
      v-if="label"
      class="csp-radio-group__legend"
    >
      {{ label }}
    </legend>

    <div
      class="csp-radio-group__items"
      :class="{ 'csp-radio-group__items--grid': columns > 1 }"
      :style="columns > 1 ? { '--csp-radio-group-columns': columns } : undefined"
    >
      <CspRadio
        v-for="option in options"
        :key="option.value"
        :value="option.value"
        :label="option.label"
        :hint="option.hint"
        :disabled="disabled || option.disabled"
        :size="size"
        :error="error"
      >
        <slot
          name="option"
          :option="option"
        >
          {{ option.label }}
        </slot>
      </CspRadio>
    </div>

    <div
      :id="messagesId"
      class="csp-radio-group__messages"
      aria-live="polite"
    >
      <p
        v-if="error && errorMessage"
        class="csp-radio-group__error"
      >
        <CspIcon
          name="ri:error-warning-fill"
          :size="14"
        />
        {{ errorMessage }}
      </p>
    </div>
  </RadioGroupRoot>
</template>

<style scoped lang="scss">
.csp-radio-group {
  border: none;
  padding: 0;
  margin: 0;
  min-width: 0;
}

.csp-radio-group__legend {
  font-size: 0.875rem;
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-default-grey);
  margin-bottom: var(--csp-field-legend-gap);
  padding: 0;
}

.csp-radio-group__items {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.csp-radio-group__items--grid {
  display: grid;
  grid-template-columns: repeat(var(--csp-radio-group-columns), minmax(0, 1fr));
  gap: var(--csp-space-3) var(--csp-space-4);
}

.csp-radio-group--disabled {
  .csp-radio-group__legend {
    color: var(--text-disabled-grey);
  }
}

.csp-radio-group--error {
  border-inline-start: var(--csp-field-error-bar-width) solid var(--border-plain-error);
  padding-inline-start: var(--csp-field-error-padding-start);

  .csp-radio-group__legend {
    color: var(--text-default-error);
  }
}

.csp-radio-group__messages:not(:empty) {
  margin-top: var(--csp-field-messages-gap);
}

.csp-radio-group__error {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  color: var(--text-default-error);
  font-size: 0.75rem;
  margin: 0;
}
</style>
