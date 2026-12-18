import type { Activity } from '../types'
import type { ActivityContext } from './activityPhrase'
import { describe, expect, it } from 'vitest'
import { ACTIVITE, CANDIDATURE_ALICE, RECRUTEMENT_UUID } from '@/test/fixtures/candidatures'
import { CONVERSATION_UUID } from '@/test/fixtures/messages'
import { activityPhrase } from './activityPhrase'

function phrase(activity: Partial<Activity>, context: ActivityContext = 'candidature'): string | undefined {
  return activityPhrase({ ...ACTIVITE, ...activity }, context)?.map(part => part.strong ? `[${part.text}]` : part.text).join('')
}

function link(activity: Partial<Activity>, context: ActivityContext = 'candidature') {
  return activityPhrase({ ...ACTIVITE, ...activity }, context)?.find(part => part.link)?.link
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

  it('leads a message to its conversation', () => {
    expect(link({ event_name: 'MessageCree', details: { type: 'message', related_type: 'conversation', related_id: CONVERSATION_UUID } }))
      .toEqual({ target: 'conversation', candidatureUuid: CANDIDATURE_ALICE, conversationUuid: CONVERSATION_UUID })
  })

  it('links the motif de refus to the candidature only from another history', () => {
    expect(link({ event_name: 'MotifRefusModifie' })).toBeUndefined()
    expect(link({ event_name: 'MotifRefusModifie' }, 'recrutement')).toEqual({ target: 'candidature', candidatureUuid: CANDIDATURE_ALICE })
  })

  it('has no phrase for an event shown in no history', () => {
    expect(phrase({ event_name: 'ProfilAgentCree' })).toBeUndefined()
  })

  describe('in the recrutement history', () => {
    it('leads the candidat to their candidature', () => {
      const parts = activityPhrase({ ...ACTIVITE, event_name: 'CandidatureEtiquettePosee', details: { name: 'Expert' } }, 'recrutement')

      expect(parts?.find(part => part.text === 'Alice Dupont')?.link).toEqual({ target: 'candidature', candidatureUuid: CANDIDATURE_ALICE })
    })

    it('links the candidature once when the motif de refus already leads to it', () => {
      const parts = activityPhrase({ ...ACTIVITE, event_name: 'MotifRefusModifie' }, 'recrutement')

      expect(parts?.filter(part => part.link).map(part => part.text)).toEqual(['motif de refus'])
    })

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

    it('leads an etape to the process of its recrutement, even once deleted', () => {
      const etapeDeleted: Partial<Activity> = { event_name: 'EtapeSupprimee', object_type: 'recrutement', object_id: RECRUTEMENT_UUID, details: { name: 'Test technique' } }

      expect(link(etapeDeleted, 'recrutement')).toEqual({ target: 'recrutementEtapes', recrutementUuid: RECRUTEMENT_UUID })
    })

    it('quotes the former and new names of a renamed etape', () => {
      expect(phrase({ event_name: 'EtapeRenommee', details: { name: 'Entretien RH', old_name: 'Entretien' } }, 'recrutement'))
        .toBe('a renommé l\'étape «\u00A0[Entretien]\u00A0» en «\u00A0[Entretien RH]\u00A0»')
    })
  })

  describe('in the organisme history', () => {
    it('elides the preposition before a former role starting with a vowel', () => {
      expect(phrase({ event_name: 'AgentOrganismeRoleModifie', membre_prenom: 'Alice', membre_nom: 'Solhiac', details: { role: 'superviseur', old_role: 'agent' } }, 'organisme'))
        .toBe('a passé [Alice Solhiac] d\'Agent à Superviseur')
    })

    it('leads an etape of the organisme to its etapes, unless deleted', () => {
      const etape: Partial<Activity> = { object_type: 'organisme', details: { name: 'Contrôle financier' } }

      expect(link({ ...etape, event_name: 'EtapeAjoutee' }, 'organisme')).toEqual({ target: 'organismeEtapes' })
      expect(link({ ...etape, event_name: 'EtapeSupprimee' }, 'organisme')).toBeUndefined()
    })

    it('leads a tag to the tags of the organisme, unless deleted', () => {
      const tag: Partial<Activity> = { object_type: 'organisme', details: { name: 'Expert' } }

      expect(link({ ...tag, event_name: 'TagCree' }, 'organisme')).toEqual({ target: 'organismeTags' })
      expect(link({ ...tag, event_name: 'TagSupprime' }, 'organisme')).toBeUndefined()
    })

    it('says a tag was renamed and recoloured at once', () => {
      expect(phrase({ event_name: 'TagModifie', details: { name: 'Expert senior', old_name: 'Expert', old_color: 'bleu' } }, 'organisme'))
        .toBe('a renommé l\'étiquette [Expert] en [Expert senior] et changé sa couleur')
    })

    it('says only the colour of a tag changed', () => {
      expect(phrase({ event_name: 'TagModifie', details: { name: 'Expert', old_color: 'bleu' } }, 'organisme'))
        .toBe('a changé la couleur de l\'étiquette [Expert]')
    })
  })
})
