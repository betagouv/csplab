import type { LocationQuery, LocationQueryRaw } from 'vue-router'
import type { SentWithinDays } from '../constants/candidature'
import type { CandidaturesFilters } from './filters'
import { SENT_WITHIN_LABELS } from '../constants/candidature'

function values(query: LocationQuery, key: string): string[] {
  return [query[key]].flat().filter(value => typeof value === 'string')
}

function isSentWithinDays(value: string): value is SentWithinDays {
  return Object.hasOwn(SENT_WITHIN_LABELS, value)
}

export function filtersFromQuery(query: LocationQuery): CandidaturesFilters {
  return {
    etapes: values(query, 'etape'),
    tags: values(query, 'tag'),
    unreadOnly: values(query, 'unread').includes('true'),
    sentWithinDays: values(query, 'sent_within').find(isSentWithinDays) ?? null,
  }
}

export function withFiltersQuery(
  query: LocationQuery,
  { etapes, tags, unreadOnly, sentWithinDays }: CandidaturesFilters,
): LocationQueryRaw {
  return {
    ...query,
    etape: etapes.length > 0 ? etapes : undefined,
    tag: tags.length > 0 ? tags : undefined,
    unread: unreadOnly ? 'true' : undefined,
    sent_within: sentWithinDays ?? undefined,
  }
}
