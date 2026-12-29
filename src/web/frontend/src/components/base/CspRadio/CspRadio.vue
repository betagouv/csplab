<script setup lang="ts">
import { RadioGroupIndicator, RadioGroupItem } from 'reka-ui'

export type CspRadioSize = 'sm' | 'md' | 'lg'

export interface CspRadioProps {
  value: string
  label: string
  hint?: string
  disabled?: boolean
  size?: CspRadioSize
  error?: boolean
}

withDefaults(defineProps<CspRadioProps>(), {
  hint: undefined,
  disabled: false,
  size: 'md',
  error: false,
})
</script>

<template>
  <label
    class="csp-radio"
    :class="[
      `csp-radio--${size}`,
      { 'csp-radio--disabled': disabled },
      { 'csp-radio--error': error },
      { 'csp-radio--with-hint': hint },
    ]"
  >
    <RadioGroupItem
      class="csp-radio__control"
      :value="value"
      :disabled="disabled"
    >
      <RadioGroupIndicator class="csp-radio__indicator" />
    </RadioGroupItem>
    <span class="csp-radio__text">
      <span class="csp-radio__label"><slot>{{ label }}</slot></span>
      <span
        v-if="hint"
        class="csp-radio__hint"
      >
        {{ hint }}
      </span>
    </span>
  </label>
</template>

<style scoped lang="scss">
@use '@/styles/forced-colors';

.csp-radio {
  display: inline-flex;
  align-items: center;
  gap: var(--csp-radio-gap);
  cursor: pointer;
  font-size: var(--csp-radio-font-size);
  color: var(--csp-radio-color);

  --csp-radio-gap: 0.5rem;
  --csp-radio-font-size: 0.875rem;
  --csp-radio-color: var(--text-default-grey);
  --csp-radio-size: 1.125rem;
  --csp-radio-indicator-size: 0.5rem;
}

.csp-radio--with-hint {
  align-items: flex-start;
}

.csp-radio--sm {
  --csp-radio-size: 1rem;
  --csp-radio-font-size: 0.75rem;
  --csp-radio-gap: 0.375rem;
  --csp-radio-indicator-size: 0.375rem;
}

.csp-radio--lg {
  --csp-radio-size: 1.375rem;
  --csp-radio-font-size: 1rem;
  --csp-radio-gap: 0.625rem;
  --csp-radio-indicator-size: 0.625rem;
}

.csp-radio--disabled {
  cursor: not-allowed;
  color: var(--text-disabled-grey);

  .csp-radio__hint {
    color: var(--text-disabled-grey);
  }
}

.csp-radio__control {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: var(--csp-radio-size);
  height: var(--csp-radio-size);
  flex: 0 0 auto;
  border-radius: 50%;
  border: 1px solid var(--border-action-high-blue-france);
  background: transparent;
  padding: 0;
  cursor: inherit;

  &[data-state='checked'] {
    border-color: var(--border-active-blue-france);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.csp-radio:not(.csp-radio--disabled) {
  &:hover .csp-radio__control {
    background: var(--background-default-grey-hover);
  }

  &:active .csp-radio__control {
    background: var(--background-default-grey-active);
  }
}

.csp-radio--error .csp-radio__control {
  border-color: var(--border-plain-error);
}

.csp-radio__control[data-disabled] {
  border-color: var(--border-disabled-grey);
}

.csp-radio__indicator {
  display: block;
  width: var(--csp-radio-indicator-size);
  height: var(--csp-radio-indicator-size);
  border-radius: 50%;
  background: var(--background-active-blue-france);

  @include forced-colors.fill;

  &[data-disabled] {
    background: var(--background-disabled-grey);

    @include forced-colors.fill(GrayText);
  }
}

.csp-radio__text {
  display: flex;
  flex-direction: column;
  gap: var(--csp-field-hint-gap);
  user-select: none;
}

.csp-radio__label {
  line-height: var(--csp-radio-size);
}

.csp-radio__hint {
  font-size: 0.75rem;
  line-height: 1.5;
  color: var(--text-mention-grey);
}
</style>
