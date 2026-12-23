import type { Ref, WritableComputedRef } from 'vue'
import type { CspSelectOption } from '@/components/base/CspSelect/CspSelect.vue'
import { computed } from 'vue'

export function labelOptions<T extends string>(labels: Record<T, string>): { value: T, label: string }[] {
  return (Object.keys(labels) as T[]).map(value => ({ value, label: labels[value] }))
}

export const FILTER_ALL = 'all'

export function withAllOption<T extends string>(label: string, options: CspSelectOption<T>[]): CspSelectOption<T | typeof FILTER_ALL>[] {
  return [{ value: FILTER_ALL, label }, ...options]
}

export function selectModel<T extends string>(model: Ref<T | null>): WritableComputedRef<T | typeof FILTER_ALL> {
  return computed({
    get: () => model.value ?? FILTER_ALL,
    set: (value) => {
      model.value = value === FILTER_ALL ? null : value
    },
  })
}
