import type { InjectionKey, MaybeRefOrGetter } from 'vue'
import type {
  CandidatureListe,
  EtapeRecrutement,
  KanbanCard,
  KanbanColumn,
} from '../types'
import type { ActiveFilter, CandidaturesFilters } from '../utils/filters'
import type { CspCheckboxGroupOption } from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import type { CspTableSort } from '@/components/base/CspDataTable/table'
import type { TagSummary } from '@/features/tags/types'
import { computed, inject, provide, ref, shallowRef, toValue, watch } from 'vue'
import { useDebounce } from '@/composables/async/useDebounce'
import { useDraft } from '@/composables/storage/useDraft'
import {
  emptyCandidaturesFilters,
  listActiveFilters,
  matchesFilters,
  matchesSearch,
} from '../utils/filters'

const SEARCH_DEBOUNCE_MS = 500

export type CandidaturesFiltersContext = ReturnType<typeof createCandidaturesFilters>

const KEY: InjectionKey<CandidaturesFiltersContext> = Symbol('candidatures-filters')

interface FilteredRecrutement {
  etapes: EtapeRecrutement[]
  results: CandidatureListe[]
}

export function createCandidaturesFilters(
  recrutement: MaybeRefOrGetter<FilteredRecrutement | undefined>,
  openCandidatureUuid?: MaybeRefOrGetter<string | undefined>,
) {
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

  // The open candidature stays listed even once it stops matching, as when reading its last unread conversation.
  function isShown(candidature: KanbanCard, etapeUuid: string): boolean {
    return candidature.uuid === toValue(openCandidatureUuid)
      || (matchesFilters(candidature, etapeUuid, applied) && matchesSearch(candidature.candidat, appliedSearch.value))
  }

  function filterEtapes(etapes: KanbanColumn[]): KanbanColumn[] {
    return etapes.map(etape => ({
      ...etape,
      candidatures: etape.candidatures.filter(candidature => isShown(candidature, etape.uuid)),
    }))
  }

  function filterCandidatures(rows: CandidatureListe[]): CandidatureListe[] {
    return rows.filter(row => isShown(row, row.etape.uuid))
  }

  function hasNoMatch(rows: CandidatureListe[]): boolean {
    return rows.length > 0 && filterCandidatures(rows).length === 0
  }

  const etapeOptions = computed<CspCheckboxGroupOption[]>(() =>
    (toValue(recrutement)?.etapes ?? []).map(etape => ({ value: etape.uuid, label: etape.nom })),
  )

  const presentTags = computed(() =>
    new Map((toValue(recrutement)?.results ?? []).flatMap(({ tags }) => tags).map(tag => [tag.uuid, tag])),
  )

  // Keeps the name of an applied tag once no candidature carries it.
  const knownTags = shallowRef(new Map<string, TagSummary>())
  watch(presentTags, (tags) => {
    knownTags.value = new Map([...knownTags.value, ...tags])
  }, { immediate: true })

  const availableTags = computed(() =>
    [...knownTags.value.values()]
      .filter(({ uuid }) => presentTags.value.has(uuid) || applied.tags.includes(uuid))
      .sort((a, b) => a.name.localeCompare(b.name, 'fr')),
  )

  const activeFilters = computed(() => listActiveFilters(applied, etapeOptions.value, availableTags.value))

  function removeFilter(key: ActiveFilter['key']): void {
    Object.assign(applied, { [key]: emptyCandidaturesFilters()[key] })
  }

  function restore(filters: CandidaturesFilters): void {
    Object.assign(draft, filters)
    apply()
  }

  function dropUnknownChoices(): void {
    for (const filters of [draft, applied]) {
      filters.etapes = filters.etapes.filter(uuid => etapeOptions.value.some(({ value }) => value === uuid))
      filters.tags = filters.tags.filter(uuid => presentTags.value.has(uuid))
    }
  }

  const listeSort = ref<CspTableSort | null>(null)

  function reset(): void {
    resetDraft()
    search.value = ''
    appliedSearch.value = ''
  }

  return {
    draft,
    applied,
    restore,
    dropUnknownChoices,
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
    availableTags,
    activeFilters,
    removeFilter,
    listeSort,
  }
}

export function provideCandidaturesFilters(...args: Parameters<typeof createCandidaturesFilters>): CandidaturesFiltersContext {
  const filters = createCandidaturesFilters(...args)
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
