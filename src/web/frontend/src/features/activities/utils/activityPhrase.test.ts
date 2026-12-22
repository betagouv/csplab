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

  it('removes a tag from the candidature or from a note', () => {
    expect(phrase({ event_name: 'CandidatureEtiquetteRetiree', details: { name: 'Expert' } })).toBe('a retiré l\'étiquette [Expert]')
    expect(phrase({ event_name: 'NoteEtiquetteRetiree', details: { name: 'Expert' } })).toBe('a retiré l\'étiquette [Expert] d\'une note')
  })

  it.each(['CandidatureEtiquetteRetiree', 'NoteEtiquetteRetiree'] as const)('says that the tag of %s was deleted from the organisme', (event_name) => {
    expect(phrase({ event_name, details: { name: 'Expert', cause: 'suppression' } })).toBe('a supprimé l\'étiquette [Expert] de l\'organisme')
  })

  it('places the tag of a note on the note', () => {
    expect(phrase({ event_name: 'NoteEtiquettePosee', details: { name: 'Expert' } }))
      .toBe('a ajouté l\'étiquette [Expert] à une note')
  })

  it('names the conversation opened, unless its subject is unknown', () => {
    expect(phrase({ event_name: 'ConversationCreee', conversation_subject: 'Organisation de l\'entretien' }))
      .toBe('a ouvert le fil «\u00A0Organisation de l\'entretien\u00A0»')
    expect(phrase({ event_name: 'ConversationCreee' })).toBe('a ouvert le fil de discussion')
  })

  it('names the conversation of a message, unless its subject is unknown', () => {
    expect(phrase({ event_name: 'MessageCree', conversation_subject: 'Organisation de l\'entretien' }))
      .toBe('a envoyé un message dans le fil «\u00A0Organisation de l\'entretien\u00A0»')
    expect(phrase({ event_name: 'MessageCree' })).toBe('a envoyé un message')
  })

  it('names the document added, unless its name is unknown', () => {
    expect(phrase({ event_name: 'DocumentAjoute', document_name: 'cv.pdf' })).toBe('a ajouté le document [cv.pdf]')
    expect(phrase({ event_name: 'DocumentAjoute' })).toBe('a ajouté un document')
  })

  it.each([
    ['NoteAjoutee', 'a ajouté une note'],
    ['NoteEditee', 'a modifié une note'],
    ['NoteSupprimee', 'a supprimé une note'],
  ] as const)('says that the note of %s is personal only when it is known to be', (event_name, expected) => {
    expect(phrase({ event_name, details: { is_private: true } })).toBe(`${expected} personnelle`)
    expect(phrase({ event_name, details: { is_private: false } })).toBe(expected)
    expect(phrase({ event_name })).toBe(expected)
  })

  it('says that a note went from personal to team, and back', () => {
    expect(phrase({ event_name: 'NotePartagee' })).toBe('a passé une note personnelle en note d\'équipe')
    expect(phrase({ event_name: 'NoteUnshared' })).toBe('a passé une note d\'équipe en note personnelle')
  })

  it('says that the motif de refus changed', () => {
    expect(phrase({ event_name: 'MotifRefusModifie' })).toBe('a modifié le motif de refus')
  })

  it('has no phrase for an event outside the candidature', () => {
    expect(phrase({ event_name: 'OrganismeCree' })).toBeUndefined()
  })
})
