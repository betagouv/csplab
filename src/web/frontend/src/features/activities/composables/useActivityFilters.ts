import type { MaybeRefOrGetter, Ref } from 'vue'
import type { ActivityEventType } from '../types'
import { computed, ref, toValue, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

export function useActivityFilters(availableTypes: ActivityEventType[]) {
  const route = useRoute()
  const router = useRouter()

  const page = ref(1)

  const eventTypes = computed<ActivityEventType[]>({
    get: () => {
      const requested = [route.query.event_type].flat()
      return availableTypes.filter(type => requested.includes(type))
    },
    set: (types) => {
      void router.push({ query: { ...route.query, event_type: types.length > 0 ? types : undefined } })
    },
  })

  watch(() => eventTypes.value.join(), () => {
    page.value = 1
  })

  return { page, eventTypes }
}

export function useActivityFiltersDraft(
  applied: Ref<ActivityEventType[]>,
  availableTypes: MaybeRefOrGetter<ActivityEventType[]>,
) {
  const draft = ref<string[]>([])

  const canReset = computed(() => applied.value.length > 0 || draft.value.length > 0)

  function syncDraft(): void {
    draft.value = [...applied.value]
  }

  function apply(): void {
    applied.value = toValue(availableTypes).filter(type => draft.value.includes(type))
  }

  function reset(): void {
    draft.value = []
    applied.value = []
  }

  return { draft, canReset, syncDraft, apply, reset }
}
