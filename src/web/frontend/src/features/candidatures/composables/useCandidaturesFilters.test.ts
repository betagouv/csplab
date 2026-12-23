import type {
  EtapeRecrutement,
  KanbanColumn,
  RecrutementListe,
} from '../types'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { nextTick, shallowRef } from 'vue'
import { TAG_SENIOR, TAG_TO_RECALL } from '@/test/fixtures/tags'
import { withScope } from '@/test/scope'
import { createCandidaturesFilters } from './useCandidaturesFilters'

const ETAPE_RECEPTION = 'cccccccc-0001-0001-0001-000000000001'
const ETAPE_PRESELECTION = 'cccccccc-0001-0001-0001-000000000002'
const ETAPE_ENTRETIEN = 'cccccccc-0001-0001-0001-000000000003'

function makeRecrutementEtapes(): EtapeRecrutement[] {
  return [
    { uuid: ETAPE_RECEPTION, nom: 'Réception des candidatures', categorie: 'ENTREE' },
    { uuid: ETAPE_PRESELECTION, nom: 'Présélection', categorie: 'EN_COURS' },
    { uuid: ETAPE_ENTRETIEN, nom: 'Entretien', categorie: 'EN_COURS' },
  ]
}

function makeEtapes(): KanbanColumn[] {
  return [
    {
      uuid: ETAPE_RECEPTION,
      nom: 'Réception des candidatures',
      categorie: 'ENTREE',
      candidatures: [
        {
          uuid: 'dddddddd-0001-0001-0001-000000000001',
          date_soumission: '2025-06-10T09:15:00Z',
          date_derniere_activite: '2025-06-11T10:00:00Z',
          unread_conversations: 0,
          tags: [],
          candidat: { uuid: 'eeeeeeee-0001', nom: 'Dupont', prenom: 'Alice' },
        },
        {
          uuid: 'dddddddd-0001-0001-0001-000000000002',
          date_soumission: '2025-06-11T14:30:00Z',
          date_derniere_activite: '2025-06-12T09:15:00Z',
          unread_conversations: 0,
          tags: [],
          candidat: { uuid: 'eeeeeeee-0002', nom: 'Martin', prenom: 'Bruno' },
        },
      ],
    },
    {
      uuid: ETAPE_PRESELECTION,
      nom: 'Présélection',
      categorie: 'EN_COURS',
      candidatures: [
        {
          uuid: 'dddddddd-0001-0001-0001-000000000005',
          date_soumission: '2025-06-08T10:00:00Z',
          date_derniere_activite: '2025-06-11T10:00:00Z',
          unread_conversations: 0,
          tags: [],
          candidat: { uuid: 'eeeeeeee-0005', nom: 'Bernard', prenom: 'Élise' },
        },
      ],
    },
  ]
}

function makeListe(): RecrutementListe {
  return {
    count: 3,
    next: null,
    previous: null,
    results: [
      {
        uuid: 'dddddddd-0001-0001-0001-000000000001',
        date_soumission: '2025-06-10T09:15:00Z',
        date_derniere_activite: '2025-06-11T10:00:00Z',
        unread_conversations: 0,
        tags: [],
        candidat: { uuid: 'eeeeeeee-0001', nom: 'Dupont', prenom: 'Alice' },
        etape: { uuid: ETAPE_RECEPTION, nom: 'Réception des candidatures', categorie: 'ENTREE' },
      },
      {
        uuid: 'dddddddd-0001-0001-0001-000000000002',
        date_soumission: '2025-06-11T14:30:00Z',
        date_derniere_activite: '2025-06-12T09:15:00Z',
        unread_conversations: 0,
        tags: [],
        candidat: { uuid: 'eeeeeeee-0002', nom: 'Martin', prenom: 'Bruno' },
        etape: { uuid: ETAPE_RECEPTION, nom: 'Réception des candidatures', categorie: 'ENTREE' },
      },
      {
        uuid: 'dddddddd-0001-0001-0001-000000000005',
        date_soumission: '2025-06-08T10:00:00Z',
        date_derniere_activite: '2025-06-11T10:00:00Z',
        unread_conversations: 0,
        tags: [],
        candidat: { uuid: 'eeeeeeee-0005', nom: 'Bernard', prenom: 'Élise' },
        etape: { uuid: ETAPE_PRESELECTION, nom: 'Présélection', categorie: 'EN_COURS' },
      },
    ],
    etapes: [],
  }
}

function setup() {
  return { filters: withScope(() => createCandidaturesFilters({ ...makeListe(), etapes: makeRecrutementEtapes() })) }
}

describe('useCandidaturesFilters', () => {
  it('exposes unfiltered data when no filter is active', () => {
    const { filters } = setup()
    expect(filters.filterEtapes(makeEtapes())).toHaveLength(2)
    expect(filters.filterCandidatures(makeListe().results)).toHaveLength(3)
    expect(filters.activeFilters.value).toEqual([])
  })

  it('builds etape options from the recrutement etapes', () => {
    const { filters } = setup()
    expect(filters.etapeOptions.value).toEqual([
      { value: ETAPE_RECEPTION, label: 'Réception des candidatures' },
      { value: ETAPE_PRESELECTION, label: 'Présélection' },
      { value: ETAPE_ENTRETIEN, label: 'Entretien' },
    ])
  })

  it('empties the other kanban columns and filters liste rows by etape once applied', () => {
    const { filters } = setup()
    filters.draft.etapes = [ETAPE_PRESELECTION]
    expect(filters.filterEtapes(makeEtapes()).map(e => e.candidatures.length)).toEqual([2, 1])

    filters.apply()
    expect(filters.filterEtapes(makeEtapes()).map(e => [e.nom, e.candidatures.length])).toEqual([
      ['Réception des candidatures', 0],
      ['Présélection', 1],
    ])
    expect(filters.filterCandidatures(makeListe().results).map(c => c.candidat.nom)).toEqual(['Bernard'])
    expect(filters.activeFilters.value).toHaveLength(1)
  })

  it('flushes search immediately without waiting for the debounce', () => {
    const { filters } = setup()
    filters.search.value = 'martin'
    filters.flushSearch()

    expect(filters.filterCandidatures(makeListe().results).map(c => c.candidat.nom)).toEqual(['Martin'])
  })

  it('clears etape filter and search on reset', () => {
    const { filters } = setup()
    filters.draft.etapes = [ETAPE_PRESELECTION]
    filters.apply()
    filters.search.value = 'alice'
    filters.flushSearch()

    filters.reset()

    expect(filters.filterEtapes(makeEtapes()).map(e => e.candidatures.length)).toEqual([2, 1])
    expect(filters.filterCandidatures(makeListe().results)).toHaveLength(3)
    expect(filters.search.value).toBe('')
    expect(filters.canReset.value).toBe(false)
  })
})

describe('useCandidaturesFilters: tags', () => {
  it('keeps an applied tag removable once no candidature carries it', async () => {
    const [first, ...others] = makeListe().results
    const recrutement = shallowRef({ etapes: makeRecrutementEtapes(), results: [{ ...first, tags: [TAG_TO_RECALL, TAG_SENIOR] }, ...others] })
    const filters = withScope(() => createCandidaturesFilters(recrutement))
    expect(filters.availableTags.value.map(({ name }) => name)).toEqual(['À rappeler', 'Profil senior'])
    filters.draft.tags = [TAG_TO_RECALL.uuid]
    filters.apply()

    recrutement.value = { ...recrutement.value, results: makeListe().results }
    await nextTick()

    expect(filters.activeFilters.value.map(({ label }) => label)).toEqual(['Étiquette : À rappeler'])
    expect(filters.availableTags.value.map(({ name }) => name)).toEqual(['À rappeler'])
    filters.removeFilter('tags')
    expect(filters.availableTags.value).toEqual([])
    expect(filters.filterCandidatures(makeListe().results)).toHaveLength(3)
  })
})

describe('useCandidaturesFilters: debounced search', () => {
  beforeEach(() => vi.useFakeTimers())
  afterEach(() => vi.useRealTimers())

  it('applies the search term after the debounce delay', async () => {
    const { filters } = setup()
    filters.search.value = 'alice'
    await nextTick()
    expect(filters.filterCandidatures(makeListe().results)).toHaveLength(3)

    vi.advanceTimersByTime(500)
    await nextTick()

    expect(filters.filterCandidatures(makeListe().results).map(c => c.candidat.nom)).toEqual(['Dupont'])
    expect(filters.filterEtapes(makeEtapes())[0]?.candidatures.map(c => c.candidat.nom)).toEqual(['Dupont'])
  })
})
