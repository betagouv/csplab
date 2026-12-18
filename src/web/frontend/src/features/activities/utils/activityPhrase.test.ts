import type { Activity } from '../types'
import type { ActivityContext } from './activityPhrase'
import { describe, expect, it } from 'vitest'
import { ACTIVITE } from '@/test/fixtures/candidatures'
import { activityPhrase } from './activityPhrase'

function phrase(activity: Partial<Activity>, context: ActivityContext = 'candidature'): string | undefined {
  return activityPhrase({ ...ACTIVITE, ...activity }, context)?.map(part => part.strong ? `[${part.text}]` : part.text).join('')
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

  describe('in the recrutement history', () => {
    it('names the candidat moved from one etape to another', () => {
      expect(phrase({ event_name: 'CandidatureEtapeModifiee', details: { name: 'Entretien', old_name: 'Pré-qualification' } }, 'recrutement'))
        .toBe('a déplacé [Alice Dupont] de [Pré-qualification] vers [Entretien]')
    })

    it('elides the preposition before a candidat starting with a vowel', () => {
      expect(phrase({ event_name: 'CandidatureEtiquetteRetiree', details: { name: 'Expert' } }, 'recrutement'))
        .toBe('a retiré l\'étiquette [Expert] d\'[Alice Dupont]')
    })

    it('says a member moved from their former role to the new one', () => {
      expect(phrase({ event_name: 'AgentRecrutementModifie', membre_prenom: 'Abbu', membre_nom: 'Daï', details: { role: 'responsable', old_role: 'contributeur' } }, 'recrutement'))
        .toBe('a passé [Abbu Daï] de Contributeur à Responsable')
    })

    it('appoints a member whose role did not change', () => {
      expect(phrase({ event_name: 'AgentRecrutementModifie', membre_prenom: 'Abbu', membre_nom: 'Daï', details: { role: 'responsable' } }, 'recrutement'))
        .toBe('a désigné [Abbu Daï] comme Responsable')
    })

    it('says a member was removed because their account was revoked', () => {
      expect(phrase({ event_name: 'AgentRecrutementRevoque', membre_prenom: 'Abbu', membre_nom: 'Daï', details: { cause: 'revocation' } }, 'recrutement'))
        .toBe('a retiré [Abbu Daï] de l\'équipe — compte révoqué')
    })

    it('names a member that can no longer be found', () => {
      expect(phrase({ event_name: 'AgentRecrutementRevoque' }, 'recrutement')).toBe('a retiré un membre de l\'équipe')
    })

    it('quotes the former and new names of a renamed etape', () => {
      expect(phrase({ event_name: 'EtapeRenommee', details: { name: 'Entretien RH', old_name: 'Entretien' } }, 'recrutement'))
        .toBe('a renommé l\'étape «\u00A0[Entretien]\u00A0» en «\u00A0[Entretien RH]\u00A0»')
    })
  })
})
