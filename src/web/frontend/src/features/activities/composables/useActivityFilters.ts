import type { MaybeRefOrGetter, Ref } from 'vue'
import type { LocationQueryRaw } from 'vue-router'
import type { ActivityEventType } from '../types'
import { computed, ref, toValue } from 'vue'
import { useRoute, useRouter } from 'vue-router'

export function useActivityFilters(availableTypes: ActivityEventType[]) {
  const route = useRoute()
  const router = useRouter()

  function updateQuery(query: LocationQueryRaw): void {
    void router.push({ query: { ...route.query, ...query } })
  }

  const page = computed<number>({
    get: () => Math.max(1, Number.parseInt(String(route.query.page)) || 1),
    set: value => updateQuery({ page: value > 1 ? value : undefined }),
  })

  const eventTypes = computed<ActivityEventType[]>({
    get: () => {
      const requested = [route.query.event_type].flat()
      return availableTypes.filter(type => requested.includes(type))
    },
    set: (types) => {
      if (types.join() !== eventTypes.value.join()) {
        updateQuery({ event_type: types.length > 0 ? types : undefined, page: undefined })
      }
    },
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
