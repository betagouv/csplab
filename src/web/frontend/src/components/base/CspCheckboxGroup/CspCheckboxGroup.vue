<script setup lang="ts">
import { CheckboxGroupRoot } from 'reka-ui'
import { useId } from 'vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import CspFieldError from '@/components/base/CspFieldMessages/CspFieldError.vue'
import CspFieldMessages from '@/components/base/CspFieldMessages/CspFieldMessages.vue'

export interface CspCheckboxGroupOption {
  value: string
  label: string
  disabled?: boolean
}

export interface CspCheckboxGroupProps {
  options: CspCheckboxGroupOption[]
  label?: string
  name?: string
  disabled?: boolean
  size?: NonNullable<InstanceType<typeof CspCheckbox>['$props']['size']>
  error?: boolean
  errorMessage?: string
}

withDefaults(defineProps<CspCheckboxGroupProps>(), {
  disabled: false,
  size: 'md',
  error: false,
})

const messagesId = useId()

const model = defineModel<string[]>({ required: true })

function updateModel(val: unknown[]): void {
  model.value = val.filter((v): v is string => {
    return typeof v === 'string'
  })
}
</script>

<template>
  <CheckboxGroupRoot
    :aria-describedby="messagesId"
    :model-value="model"
    as="fieldset"
    class="csp-checkbox-group"
    :class="[
      { 'csp-checkbox-group--disabled': disabled },
      { 'csp-checkbox-group--error': error },
    ]"
    :name="name"
    :disabled="disabled"
    @update:model-value="updateModel"
  >
    <legend
      v-if="label"
      class="csp-checkbox-group__legend"
    >
      {{ label }}
    </legend>

    <div class="csp-checkbox-group__items">
      <CspCheckbox
        v-for="option in options"
        :key="option.value"
        :value="option.value"
        :label="option.label"
        :disabled="disabled || option.disabled"
        :size="size"
        :error="error"
      />
    </div>

    <CspFieldMessages :id="messagesId">
      <CspFieldError v-if="error && errorMessage">
        {{ errorMessage }}
      </CspFieldError>
    </CspFieldMessages>
  </CheckboxGroupRoot>
</template>

<style scoped lang="scss">
.csp-checkbox-group {
  border: none;
  padding: 0;
  margin: 0;
  min-width: 0;
}

.csp-checkbox-group__legend {
  font-size: 0.875rem;
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-default-grey);
  margin-bottom: var(--csp-field-legend-gap);
  padding: 0;
}

.csp-checkbox-group__items {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.csp-checkbox-group--disabled {
  .csp-checkbox-group__legend {
    color: var(--text-disabled-grey);
  }
}

.csp-checkbox-group--error {
  border-inline-start: var(--csp-field-error-bar-width) solid var(--border-plain-error);
  padding-inline-start: var(--csp-field-error-padding-start);

  .csp-checkbox-group__legend {
    color: var(--text-default-error);
  }
}
</style>
