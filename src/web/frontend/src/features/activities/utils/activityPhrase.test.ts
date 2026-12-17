import type { Activity } from '../types'
import { describe, expect, it } from 'vitest'
import { ACTIVITE } from '@/test/fixtures/candidatures'
import { activityPhrase } from './activityPhrase'

function phrase(activity: Partial<Activity>): string | undefined {
  return activityPhrase({ ...ACTIVITE, ...activity })?.map(part => part.strong ? `[${part.text}]` : part.text).join('')
}

describe('activityPhrase', () => {
  it('moves the candidature from the former etape to the new one', () => {
    expect(phrase({ event_name: 'CandidatureEtapeModifiee', details: { name: 'Entretien', old_name: 'Pré-qualification' } }))
      .toBe('a déplacé la candidature de [Pré-qualification] vers [Entretien]')
  })

  it('elides the preposition before a former etape starting with a vowel', () => {
    expect(phrase({ event_name: 'CandidatureEtapeModifiee', details: { name: 'Refusée', old_name: 'Entretien' } }))
      .toBe('a déplacé la candidature d\'[Entretien] vers [Refusée]')
  })

  it('moves the candidature without origin when the former etape is missing', () => {
    expect(phrase({ event_name: 'CandidatureEtapeModifiee', details: { name: 'Entretien' } }))
      .toBe('a déplacé la candidature vers [Entretien]')
  })

  it('says a tag was removed because it was deleted', () => {
    expect(phrase({ event_name: 'CandidatureEtiquetteRetiree', details: { name: 'Expert', cause: 'suppression' } }))
      .toBe('a retiré l\'étiquette [Expert] — étiquette supprimée')
  })

  it('places the tag of a note on the note', () => {
    expect(phrase({ event_name: 'NoteEtiquettePosee', details: { name: 'Expert' } }))
      .toBe('a ajouté l\'étiquette [Expert] à une note')
  })

  it('has no phrase for an event outside the candidature', () => {
    expect(phrase({ event_name: 'OrganismeCree' })).toBeUndefined()
  })
})
