import type { MaybeRefOrGetter } from 'vue'
import type { OrganismeParams } from '@/api/params'
import { useQuery } from '@pinia/colada'
import { computed, ref, toValue } from 'vue'
import { organismeActivitiesQuery } from '../queries'

export function useOrganismeActivities(params: MaybeRefOrGetter<OrganismeParams>) {
  const page = ref(1)
  const query = useQuery(() => organismeActivitiesQuery({ ...toValue(params), page: page.value }))

  return {
    page,
    activities: computed(() => query.data.value?.results ?? []),
    count: computed(() => query.data.value?.count ?? 0),
    pending: query.isPending,
    error: query.error,
  }
}
