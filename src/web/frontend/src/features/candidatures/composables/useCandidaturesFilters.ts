import type { InjectionKey, MaybeRefOrGetter } from 'vue'
import type {
  CandidatureListe,
  EtapeRecrutement,
  KanbanColumn,
} from '../types'
import type { ActiveFilter } from '../utils/filters'
import type { CspCheckboxGroupOption } from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import type { CspTableSort } from '@/components/base/CspDataTable/table'
import { computed, inject, provide, ref, toValue, watch } from 'vue'
import { useDebounce } from '@/composables/async/useDebounce'
import { useDraft } from '@/composables/storage/useDraft'
import {
  emptyCandidaturesFilters,
  listActiveFilters,
  matchesEtape,
  matchesSearch,
} from '../utils/filters'

const SEARCH_DEBOUNCE_MS = 500

export type CandidaturesFiltersContext = ReturnType<typeof createCandidaturesFilters>

const KEY: InjectionKey<CandidaturesFiltersContext> = Symbol('candidatures-filters')

export function createCandidaturesFilters(recrutementEtapes: MaybeRefOrGetter<EtapeRecrutement[]>) {
  const {
    draft,
    applied,
    canReset,
    syncDraft,
    apply,
    reset: resetDraft,
  } = useDraft(emptyCandidaturesFilters)

  const search = ref('')
  const appliedSearch = ref('')
  const debouncedSearch = useDebounce(search, SEARCH_DEBOUNCE_MS)

  watch(debouncedSearch, (value) => {
    appliedSearch.value = value
  })

  function flushSearch(): void {
    appliedSearch.value = search.value
  }

  function filterEtapes(etapes: KanbanColumn[]): KanbanColumn[] {
    return etapes.map(etape => ({
      ...etape,
      candidatures: etape.candidatures.filter(candidature =>
        matchesEtape(etape.uuid, applied)
        && matchesSearch(candidature.candidat, appliedSearch.value),
      ),
    }))
  }

  function filterCandidatures(rows: CandidatureListe[]): CandidatureListe[] {
    return rows.filter(row =>
      matchesEtape(row.etape.uuid, applied)
      && matchesSearch(row.candidat, appliedSearch.value),
    )
  }

  function hasNoMatch(rows: CandidatureListe[]): boolean {
    return rows.length > 0 && filterCandidatures(rows).length === 0
  }

  const etapeOptions = computed<CspCheckboxGroupOption[]>(() =>
    toValue(recrutementEtapes).map(etape => ({ value: etape.uuid, label: etape.nom })),
  )

  const activeFilters = computed(() => listActiveFilters(applied, etapeOptions.value))

  function removeFilter(key: ActiveFilter['key']): void {
    applied[key] = emptyCandidaturesFilters()[key]
  }

  const listeSort = ref<CspTableSort | null>(null)

  function reset(): void {
    resetDraft()
    search.value = ''
    appliedSearch.value = ''
  }

  return {
    draft,
    canReset,
    syncDraft,
    apply,
    reset,
    search,
    flushSearch,
    filterEtapes,
    filterCandidatures,
    hasNoMatch,
    etapeOptions,
    activeFilters,
    removeFilter,
    listeSort,
  }
}

export function provideCandidaturesFilters(recrutementEtapes: MaybeRefOrGetter<EtapeRecrutement[]>): CandidaturesFiltersContext {
  const filters = createCandidaturesFilters(recrutementEtapes)
  provide(KEY, filters)
  return filters
}

export function useCandidaturesFilters(): CandidaturesFiltersContext {
  const filters = inject(KEY, null)
  if (!filters) {
    throw new Error('useCandidaturesFilters must be used within provideCandidaturesFilters')
  }
  return filters
}
