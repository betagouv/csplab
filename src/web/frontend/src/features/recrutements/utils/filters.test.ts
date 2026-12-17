import type { RecrutementBase, RecrutementsActifs } from '../types'
import { describe, expect, it } from 'vitest'
import { invitation, responsable } from '@/test/fixtures/recrutements'
import {
  emptyRecrutementsFilters,
  matchesFilters,
  recrutementSearchableText,
  responsableOptions,
} from './filters'

function makeRow(overrides: Partial<RecrutementsActifs> = {}): RecrutementsActifs {
  return {
    uuid: 'rec-1',
    intitule: 'Chargé·e de mission',
    reference_csp: 'REF-001',
    unread_conversations: 0,
    responsables: [responsable('Camille', 'Durand')],
    authorized_actions: ['get_recrutement'],
    nature_offre: 'TITULAIRE_CONTRACTUEL',
    date_publication: '2026-07-01T12:00:00Z',
    derniere_activite: '2026-07-02T12:00:00Z',
    candidatures: null,
    ...overrides,
  }
}

describe('matchesFilters', () => {
  it('matches everything when no filter is set', () => {
    expect(matchesFilters(makeRow(), emptyRecrutementsFilters())).toBe(true)
  })

  it('filters by responsable and type of contrat', () => {
    const responsableFilters = { ...emptyRecrutementsFilters(), responsable: 'Camille Durand' }
    expect(matchesFilters(makeRow(), responsableFilters)).toBe(true)
    expect(matchesFilters(makeRow({ responsables: [responsable('John', 'Doe')] }), responsableFilters)).toBe(false)

    const typeFilters = { ...emptyRecrutementsFilters(), natureOffre: 'CONTRACTUEL' as const }
    expect(matchesFilters(makeRow(), typeFilters)).toBe(false)
    expect(matchesFilters(makeRow({ nature_offre: 'CONTRACTUEL' }), typeFilters)).toBe(true)
  })

  it('combines filters with a logical AND', () => {
    const filters = {
      responsable: 'Camille Durand',
      natureOffre: 'CONTRACTUEL' as const,
    }
    expect(matchesFilters(makeRow(), filters)).toBe(false)
    expect(matchesFilters(makeRow({ nature_offre: 'CONTRACTUEL' }), filters)).toBe(true)
  })
})

describe('responsableOptions', () => {
  it('offers the responsables with an account only', () => {
    const rows = [makeRow({ responsables: [responsable('Léa', 'Martin'), invitation('paul.bernard@example.gouv.fr')] })]
    expect(responsableOptions(rows)).toEqual([{ value: 'Léa Martin', label: 'Léa Martin' }])
  })
})

describe('recrutementSearchableText', () => {
  it('exposes intitulé, référence and responsable names', () => {
    const fields = recrutementSearchableText(makeRow({
      intitule: 'Développeur back-end',
      reference_csp: 'REF-042',
      unread_conversations: 0,
      responsables: [responsable('Léa', 'Martin')],
      authorized_actions: ['get_recrutement'],
    }))
    expect(fields).toContain('Développeur back-end')
    expect(fields).toContain('REF-042')
    expect(fields).toContain('Léa Martin')
  })

  it('finds an invitation by its email', () => {
    const fields = recrutementSearchableText(makeRow({ responsables: [invitation('paul.bernard@example.gouv.fr')] }))
    expect(fields).toContain('paul.bernard@example.gouv.fr')
  })

  it('includes the recruited person on archived offers', () => {
    const archived = makeRow({ intitule: 'Poste' }) as RecrutementBase & { recrute: string | null }
    archived.recrute = 'Nadia Lefèvre'
    expect(recrutementSearchableText(archived)).toContain('Nadia Lefèvre')
  })
})
