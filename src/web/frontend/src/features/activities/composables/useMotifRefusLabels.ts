import type { MaybeRefOrGetter } from 'vue'
import type { MotifRefusLabels } from '../utils/activityPhrase'
import { useQuery } from '@pinia/colada'
import { computed, toValue } from 'vue'
import { motifsRefusQuery } from '@/stores/motifsRefus'

export function useMotifRefusLabels(organismeUuid: MaybeRefOrGetter<string>) {
  const query = useQuery(() => motifsRefusQuery({ organismeUuid: toValue(organismeUuid) }))

  return {
    motifLabels: computed<MotifRefusLabels>(() => new Map(query.data.value?.map(({ value, label }) => [value, label]))),
    motifsPending: query.isPending,
  }
}
