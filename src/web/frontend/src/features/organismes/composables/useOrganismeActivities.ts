import type { MaybeRefOrGetter } from 'vue'
import type { OrganismeActivitiesParams } from '../types'
import { useQuery } from '@pinia/colada'
import { computed, toValue } from 'vue'
import { organismeActivitiesQuery } from '../queries'

export function useOrganismeActivities(params: MaybeRefOrGetter<OrganismeActivitiesParams>) {
  const query = useQuery(() => organismeActivitiesQuery(toValue(params)))

  return {
    activities: computed(() => query.data.value?.results ?? []),
    count: computed(() => query.data.value?.count ?? 0),
    pending: query.isPending,
    error: query.error,
  }
}
