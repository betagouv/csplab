import type { MaybeRefOrGetter } from 'vue'
import type { RecrutementActivitiesParams } from '../types'
import { useQuery } from '@pinia/colada'
import { computed, toValue } from 'vue'
import { useMotifRefusLabels } from '@/features/activities/composables/useMotifRefusLabels'
import { recrutementActivitiesQuery } from '../queries'

export function useRecrutementActivities(params: MaybeRefOrGetter<RecrutementActivitiesParams>) {
  const query = useQuery(() => recrutementActivitiesQuery(toValue(params)))
  const { motifLabels, motifsPending } = useMotifRefusLabels(() => toValue(params).organismeUuid)

  return {
    activities: computed(() => query.data.value?.results ?? []),
    count: computed(() => query.data.value?.count ?? 0),
    motifLabels,
    pending: computed(() => query.isPending.value || (!query.error.value && motifsPending.value)),
    error: query.error,
  }
}
