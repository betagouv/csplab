import type { MaybeRefOrGetter } from 'vue'
import type { RecrutementActivitiesParams } from '../types'
import { useQuery } from '@pinia/colada'
import { computed, toValue } from 'vue'
import { recrutementActivitiesQuery } from '../queries'

export function useRecrutementActivities(params: MaybeRefOrGetter<RecrutementActivitiesParams>) {
  const query = useQuery(() => recrutementActivitiesQuery(toValue(params)))

  return {
    activities: computed(() => query.data.value?.results ?? []),
    count: computed(() => query.data.value?.count ?? 0),
    pending: query.isPending,
    error: query.error,
  }
}
