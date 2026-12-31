import type { Candidat } from '../types'
import type { CspCheckboxGroupOption } from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import { pluralize } from '@/utils/format'
import { normalizeSearchText } from '@/utils/search'
import { formatCandidatName } from '../format'

export interface CandidaturesFilters extends Record<string, unknown> {
  etapes: string[]
}

export function emptyCandidaturesFilters(): CandidaturesFilters {
  return { etapes: [] }
}

export function matchesEtape(etapeUuid: string, filters: CandidaturesFilters): boolean {
  return filters.etapes.length === 0 || filters.etapes.includes(etapeUuid)
}

export interface ActiveFilter {
  key: 'etapes'
  label: string
  fullLabel: string
}

export function listActiveFilters(filters: CandidaturesFilters, etapeOptions: CspCheckboxGroupOption[]): ActiveFilter[] {
  const etapes = etapeOptions.filter(({ value }) => filters.etapes.includes(value)).map(({ label }) => label)
  if (etapes.length === 0) {
    return []
  }
  const name = pluralize(etapes.length, 'Étape')
  const others = etapes.length > 1 ? ` +${etapes.length - 1}` : ''
  return [{ key: 'etapes', label: `${name} : ${etapes[0]}${others}`, fullLabel: `${name} : ${etapes.join(', ')}` }]
}

export function matchesSearch(candidat: Candidat, search: string): boolean {
  const term = normalizeSearchText(search.trim())
  if (!term) {
    return true
  }
  return [
    formatCandidatName(candidat),
    `${candidat.nom} ${candidat.prenom}`,
  ].some(name => normalizeSearchText(name).includes(term))
}
