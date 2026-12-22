import type { MaybeRefOrGetter } from 'vue'
import type { RecrutementParams } from '@/api/params'
import { useQuery } from '@pinia/colada'
import { computed, ref, toValue } from 'vue'
import { recrutementActivitiesQuery } from '../queries'

export function useRecrutementActivities(params: MaybeRefOrGetter<RecrutementParams>) {
  const page = ref(1)
  const query = useQuery(() => recrutementActivitiesQuery({ ...toValue(params), page: page.value }))

  return {
    page,
    activities: computed(() => query.data.value?.results ?? []),
    count: computed(() => query.data.value?.count ?? 0),
    pending: query.isPending,
    error: query.error,
  }
}
