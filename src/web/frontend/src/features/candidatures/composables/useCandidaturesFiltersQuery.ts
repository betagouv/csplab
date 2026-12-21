import type { MaybeRefOrGetter } from 'vue'
import type { CandidaturesFiltersContext } from './useCandidaturesFilters'
import { toValue, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { filtersFromQuery, withFiltersQuery } from '../utils/filtersQuery'

export function useCandidaturesFiltersQuery(
  { applied, restore, dropUnknownChoices }: CandidaturesFiltersContext,
  isLoaded: MaybeRefOrGetter<boolean>,
): void {
  const route = useRoute()
  const router = useRouter()

  restore(filtersFromQuery(route.query))

  watch(() => toValue(isLoaded), (loaded) => {
    if (loaded) {
      dropUnknownChoices()
    }
  }, { immediate: true })

  // The links of the tab do not carry the filters: the address gets them back after each navigation.
  // The tab stays alive behind the other tabs of the recrutement, whose addresses are left alone.
  watch([() => route.fullPath, () => ({ ...applied })], () => {
    if (route.meta.candidaturesLayout === undefined) {
      return
    }
    const target = router.resolve({ query: withFiltersQuery(route.query, applied) })
    if (target.fullPath !== route.fullPath) {
      void router.replace(target)
    }
  }, { immediate: true })
}
