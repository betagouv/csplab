import type { Candidat, KanbanCard } from '../types'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { TAG_SENIOR, TAG_TO_RECALL } from '@/test/fixtures/tags'
import {
  emptyCandidaturesFilters,
  listActiveFilters,
  matchesFilters,
  matchesSearch,
} from './filters'

function makeCandidat(overrides: Partial<Candidat> = {}): Candidat {
  return {
    uuid: 'candidat-1',
    nom: 'Lefèvre',
    prenom: 'Élise',
    ...overrides,
  }
}

function makeCandidature(overrides: Partial<KanbanCard> = {}): KanbanCard {
  return {
    uuid: 'candidature-1',
    date_soumission: '2026-12-21T09:15:00',
    date_derniere_activite: '2026-12-21T09:15:00',
    unread_conversations: 0,
    tags: [],
    candidat: makeCandidat(),
    ...overrides,
  }
}

function matches(filters: Partial<ReturnType<typeof emptyCandidaturesFilters>>, candidature: Partial<KanbanCard> = {}) {
  return matchesFilters(makeCandidature(candidature), 'etape-1', { ...emptyCandidaturesFilters(), ...filters })
}

describe('matchesFilters', () => {
  afterEach(() => {
    vi.useRealTimers()
  })

  it('matches every candidature when no filter is set', () => {
    expect(matches({})).toBe(true)
  })

  it('matches only the selected etapes', () => {
    expect(matches({ etapes: ['etape-1', 'etape-2'] })).toBe(true)
    expect(matches({ etapes: ['etape-2'] })).toBe(false)
  })

  it('matches a candidature with any of the selected tags', () => {
    const tags = [TAG_TO_RECALL.uuid, TAG_SENIOR.uuid]
    expect(matches({ tags }, { tags: [TAG_SENIOR] })).toBe(true)
    expect(matches({ tags })).toBe(false)
  })

  it('matches only the candidatures with an unread conversation', () => {
    expect(matches({ unreadOnly: true }, { unread_conversations: 1 })).toBe(true)
    expect(matches({ unreadOnly: true })).toBe(false)
  })

  it('counts the current day in the last 7 days', () => {
    vi.useFakeTimers({ now: new Date('2026-12-21T08:00:00') })
    expect(matches({ sentWithinDays: '7' }, { date_soumission: '2026-12-15T00:30:00' })).toBe(true)
    expect(matches({ sentWithinDays: '7' }, { date_soumission: '2026-12-14T23:30:00' })).toBe(false)
    expect(matches({ sentWithinDays: '30' }, { date_soumission: '2026-12-14T23:30:00' })).toBe(true)
  })

  it('requires every filter at once', () => {
    const filters = { unreadOnly: true, tags: [TAG_SENIOR.uuid] }
    expect(matches(filters, { unread_conversations: 1, tags: [TAG_SENIOR] })).toBe(true)
    expect(matches(filters, { unread_conversations: 1 })).toBe(false)
  })
})

describe('listActiveFilters', () => {
  const options = [
    { value: 'etape-1', label: 'Présélection' },
    { value: 'etape-2', label: 'Entretien' },
  ]

  function labels(filters: Partial<ReturnType<typeof emptyCandidaturesFilters>>) {
    return listActiveFilters({ ...emptyCandidaturesFilters(), ...filters }, options, [TAG_TO_RECALL, TAG_SENIOR])
      .map(({ label, fullLabel }) => [label, fullLabel])
  }

  it('lists nothing when no filter is set', () => {
    expect(labels({})).toEqual([])
  })

  it('names the choices of a filter in a single entry', () => {
    expect(labels({ etapes: ['etape-2'] })).toEqual([['Étape : Entretien', 'Étape : Entretien']])
    expect(labels({ etapes: ['etape-2', 'etape-1'] })).toEqual([['Étapes : Présélection +1', 'Étapes : Présélection, Entretien']])
  })

  it('names each kind of filter', () => {
    expect(labels({ tags: [TAG_SENIOR.uuid], unreadOnly: true, sentWithinDays: '7' })).toEqual([
      ['Étiquette : Profil senior', 'Étiquette : Profil senior'],
      ['Conversations non lues', 'Conversations non lues'],
      ['7 derniers jours', 'Date de candidature : 7 derniers jours'],
    ])
  })
})

describe('matchesSearch', () => {
  it('matches every candidat on a blank search', () => {
    expect(matchesSearch(makeCandidat(), '')).toBe(true)
    expect(matchesSearch(makeCandidat(), '   ')).toBe(true)
  })

  it('matches on nom and prenom regardless of order', () => {
    expect(matchesSearch(makeCandidat(), 'lefevre')).toBe(true)
    expect(matchesSearch(makeCandidat(), 'elise')).toBe(true)
    expect(matchesSearch(makeCandidat(), 'elise lef')).toBe(true)
    expect(matchesSearch(makeCandidat(), 'lefevre el')).toBe(true)
  })

  it('is case- and accent-insensitive', () => {
    expect(matchesSearch(makeCandidat(), 'LEFÈVRE')).toBe(true)
  })

  it('returns false when the name does not contain the term', () => {
    expect(matchesSearch(makeCandidat(), 'dupont')).toBe(false)
  })
})
