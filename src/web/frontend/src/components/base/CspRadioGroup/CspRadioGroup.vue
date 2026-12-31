<script setup lang="ts" generic="T extends string = string">
import type { CspRadioSize } from '@/components/base/CspRadio/CspRadio.vue'
import { RadioGroupRoot } from 'reka-ui'
import { useId } from 'vue'
import CspFieldError from '@/components/base/CspFieldMessages/CspFieldError.vue'
import CspFieldMessages from '@/components/base/CspFieldMessages/CspFieldMessages.vue'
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
  hint?: string
  name?: string
  disabled?: boolean
  size?: CspRadioSize
  error?: boolean
  errorMessage?: string
  columns?: number
}

const props = withDefaults(defineProps<CspRadioGroupProps<NoInfer<T>>>(), {
  label: undefined,
  hint: undefined,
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

const hintId = useId()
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
    :aria-describedby="hint ? `${hintId} ${messagesId}` : messagesId"
    :model-value="model"
    as="fieldset"
    class="csp-radio-group"
    :class="{ 'csp-radio-group--disabled': disabled, 'csp-radio-group--error': error, 'csp-radio-group--with-hint': hint }"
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
    <p
      v-if="hint"
      :id="hintId"
      class="csp-radio-group__hint"
    >
      {{ hint }}
    </p>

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

    <CspFieldMessages :id="messagesId">
      <CspFieldError v-if="error && errorMessage">
        {{ errorMessage }}
      </CspFieldError>
    </CspFieldMessages>
  </RadioGroupRoot>
</template>

<style scoped lang="scss">
@use '@/styles/field';
.csp-radio-group {
  border: none;
  padding: 0;
  margin: 0;
  min-width: 0;
}

.csp-radio-group__legend {
  @include field.legend;

  font-size: 0.875rem;
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-default-grey);
  margin-bottom: var(--csp-field-legend-gap);
  padding: 0;
}

.csp-radio-group--with-hint .csp-radio-group__legend {
  margin-bottom: var(--csp-field-hint-gap);
}

.csp-radio-group__hint {
  clear: both;
  margin: 0 0 var(--csp-field-legend-gap);
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.csp-radio-group__items {
  clear: both;
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.csp-radio-group__items--grid {
  display: grid;
  grid-template-columns: repeat(var(--csp-radio-group-columns), minmax(0, 1fr));
  gap: var(--csp-space-3) var(--csp-space-4);
}

.csp-radio-group--error {
  @include field.error-bar;

  .csp-radio-group__legend {
    color: var(--text-default-error);
  }
}

.csp-radio-group--disabled {
  .csp-radio-group__legend {
    color: var(--text-disabled-grey);
  }
}
</style>
