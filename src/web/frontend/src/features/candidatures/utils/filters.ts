import type { SentWithinDays } from '../constants/candidature'
import type { Candidat, KanbanCard } from '../types'
import type { CspCheckboxGroupOption } from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import type { TagSummary } from '@/features/tags/types'
import { calendarDaysBetween } from '@/utils/date'
import { pluralize } from '@/utils/format'
import { normalizeSearchText } from '@/utils/search'
import { SENT_WITHIN_LABELS } from '../constants/candidature'
import { formatCandidatName } from '../format'

export interface CandidaturesFilters extends Record<string, unknown> {
  etapes: string[]
  tags: string[]
  unreadOnly: boolean
  sentWithinDays: SentWithinDays | null
}

export function emptyCandidaturesFilters(): CandidaturesFilters {
  return { etapes: [], tags: [], unreadOnly: false, sentWithinDays: null }
}

function matchesEtape(etapeUuid: string, { etapes }: CandidaturesFilters): boolean {
  return etapes.length === 0 || etapes.includes(etapeUuid)
}

function matchesTags(candidature: KanbanCard, { tags }: CandidaturesFilters): boolean {
  return tags.length === 0 || candidature.tags.some(({ uuid }) => tags.includes(uuid))
}

function matchesSentWithin(candidature: KanbanCard, { sentWithinDays }: CandidaturesFilters): boolean {
  return sentWithinDays === null
    || calendarDaysBetween(new Date(candidature.date_soumission), new Date()) < Number(sentWithinDays)
}

export function matchesFilters(candidature: KanbanCard, etapeUuid: string, filters: CandidaturesFilters): boolean {
  return matchesEtape(etapeUuid, filters)
    && matchesTags(candidature, filters)
    && (!filters.unreadOnly || candidature.unread_conversations > 0)
    && matchesSentWithin(candidature, filters)
}

export function isFiltering({ etapes, tags, unreadOnly, sentWithinDays }: CandidaturesFilters): boolean {
  return etapes.length > 0 || tags.length > 0 || unreadOnly || sentWithinDays !== null
}

export interface ActiveFilter {
  key: 'etapes' | 'tags' | 'unreadOnly' | 'sentWithinDays'
  label: string
  fullLabel: string
}

function choicesFilter(key: ActiveFilter['key'], name: string, choices: string[]): ActiveFilter[] {
  if (choices.length === 0) {
    return []
  }
  const title = pluralize(choices.length, name)
  const others = choices.length > 1 ? ` +${choices.length - 1}` : ''
  return [{ key, label: `${title} : ${choices[0]}${others}`, fullLabel: `${title} : ${choices.join(', ')}` }]
}

export function listActiveFilters(
  { etapes, tags, unreadOnly, sentWithinDays }: CandidaturesFilters,
  etapeOptions: CspCheckboxGroupOption[],
  availableTags: TagSummary[],
): ActiveFilter[] {
  const active = [
    ...choicesFilter('etapes', 'Étape', etapeOptions.filter(({ value }) => etapes.includes(value)).map(({ label }) => label)),
    ...choicesFilter('tags', 'Étiquette', availableTags.filter(({ uuid }) => tags.includes(uuid)).map(({ name }) => name)),
  ]
  if (unreadOnly) {
    active.push({ key: 'unreadOnly', label: 'Conversations non lues', fullLabel: 'Conversations non lues' })
  }
  if (sentWithinDays) {
    const label = SENT_WITHIN_LABELS[sentWithinDays]
    active.push({ key: 'sentWithinDays', label, fullLabel: `Date de candidature : ${label}` })
  }
  return active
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
