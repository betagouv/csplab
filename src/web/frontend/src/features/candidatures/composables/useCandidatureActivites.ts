import type { MaybeRefOrGetter } from 'vue'
import type { CandidatureParams } from '@/api/params'
import type { Activity } from '@/features/activities/types'
import { useQuery } from '@pinia/colada'
import { computed, toValue } from 'vue'
import { useMotifRefusLabels } from '@/features/activities/composables/useMotifRefusLabels'
import { candidatureActivitesQuery } from '../queries'

export function useCandidatureActivites(candidature: MaybeRefOrGetter<CandidatureParams>, limit?: number) {
  const query = useQuery(() => candidatureActivitesQuery({ ...toValue(candidature), limit }))
  const { motifLabels, motifsPending } = useMotifRefusLabels(() => toValue(candidature).organismeUuid)

  return {
    activites: computed<Activity[]>(() => query.data.value?.results ?? []),
    total: computed(() => query.data.value?.count ?? 0),
    motifLabels,
    pending: computed(() => query.isPending.value || (!query.error.value && motifsPending.value)),
    error: computed(() => query.error.value),
  }
}
