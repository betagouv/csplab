import type { Activity } from '../types'
import type { ActivityContext } from './activityPhrase'
import { describe, expect, it } from 'vitest'
import { ACTIVITE, CANDIDATURE_ALICE, MOTIFS_REFUS, RECRUTEMENT_UUID } from '@/test/fixtures/candidatures'
import { CONVERSATION_UUID } from '@/test/fixtures/messages'
import { activityPhrase } from './activityPhrase'

const MOTIF_LABELS = new Map(MOTIFS_REFUS.map(({ value, label }) => [value as string, label]))

function phrase(activity: Partial<Activity>, context: ActivityContext = 'candidature'): string | undefined {
  return activityPhrase({ ...ACTIVITE, ...activity }, context, MOTIF_LABELS)?.map(part => part.strong ? `[${part.text}]` : part.text).join('')
}

function link(activity: Partial<Activity>, context: ActivityContext = 'candidature') {
  return activityPhrase({ ...ACTIVITE, ...activity }, context, MOTIF_LABELS)?.find(part => part.link)?.link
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

  it('leads a message to its conversation', () => {
    expect(link({ event_name: 'MessageCree', details: { type: 'message', related_type: 'conversation', related_id: CONVERSATION_UUID } }))
      .toEqual({ target: 'conversation', candidatureUuid: CANDIDATURE_ALICE, conversationUuid: CONVERSATION_UUID })
  })

  it('leads a conversation opened to it, whether its subject is known or not', () => {
    const conversation = { target: 'conversation', candidatureUuid: CANDIDATURE_ALICE, conversationUuid: CONVERSATION_UUID }

    expect(link({ event_name: 'ConversationCreee', details: { id: CONVERSATION_UUID } })).toEqual(conversation)
    expect(link({ event_name: 'ConversationCreee', details: { id: CONVERSATION_UUID }, conversation_subject: 'Entretien' })).toEqual(conversation)
  })

  it('leads a document to the documents of the candidature, whether its name is known or not', () => {
    const documents = { target: 'documents', candidatureUuid: CANDIDATURE_ALICE }

    expect(link({ event_name: 'DocumentAjoute' })).toEqual(documents)
    expect(link({ event_name: 'DocumentAjoute', document_name: 'cv.pdf' })).toEqual(documents)
  })

  it('links the motif de refus to the candidature only from another history', () => {
    expect(link({ event_name: 'MotifRefusModifie' })).toBeUndefined()
    expect(link({ event_name: 'MotifRefusModifie' }, 'recrutement')).toEqual({ target: 'candidature', candidatureUuid: CANDIDATURE_ALICE })
  })

  it('names the conversation opened, unless its subject is unknown', () => {
    expect(phrase({ event_name: 'ConversationCreee', conversation_subject: 'Organisation de l\'entretien' }))
      .toBe('a ouvert le [fil] «\u00A0Organisation de l\'entretien\u00A0»')
    expect(phrase({ event_name: 'ConversationCreee' })).toBe('a ouvert le [fil de discussion]')
  })

  it('names the conversation of a message, unless its subject is unknown', () => {
    expect(phrase({ event_name: 'MessageCree', conversation_subject: 'Organisation de l\'entretien' }))
      .toBe('a envoyé un [message] dans le fil «\u00A0Organisation de l\'entretien\u00A0»')
    expect(phrase({ event_name: 'MessageCree' })).toBe('a envoyé un [message]')
  })

  it('names the document added, unless its name is unknown', () => {
    expect(phrase({ event_name: 'DocumentAjoute', document_name: 'cv.pdf' })).toBe('a ajouté le document [cv.pdf]')
    expect(phrase({ event_name: 'DocumentAjoute' })).toBe('a ajouté un [document]')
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

  it('gives the motif of a refus', () => {
    expect(phrase({ event_name: 'CandidatureEtapeModifiee', details: { name: 'Refus', old_name: 'Entretien', rejection_reason: 'experience_insuffisante' } }))
      .toBe('a déplacé la candidature d\'[Entretien] vers [Refus] pour le motif «\u00A0Expérience insuffisante\u00A0»')
  })

  it('gives the former and new motifs de refus, as far as they are known', () => {
    const details = { rejection_reason: 'autre', old_rejection_reason: 'experience_insuffisante' } as const

    expect(phrase({ event_name: 'MotifRefusModifie', details }))
      .toBe('a remplacé le [motif de refus] «\u00A0Expérience insuffisante\u00A0» par «\u00A0Autre\u00A0»')
    expect(phrase({ event_name: 'MotifRefusModifie', details: { ...details, old_rejection_reason: 'motif_retire' } }))
      .toBe('a choisi le [motif de refus] «\u00A0Autre\u00A0»')
    expect(phrase({ event_name: 'MotifRefusModifie' })).toBe('a modifié le [motif de refus]')
  })

  it('has no phrase for an event shown in no history', () => {
    expect(phrase({ event_name: 'ProfilAgentCree' })).toBeUndefined()
  })

  describe('in the recrutement history', () => {
    it('leads the candidat to their candidature', () => {
      const parts = activityPhrase({ ...ACTIVITE, event_name: 'CandidatureEtiquettePosee', details: { name: 'Expert' } }, 'recrutement', MOTIF_LABELS)

      expect(parts?.find(part => part.text === 'Alice Dupont')?.link).toEqual({ target: 'candidature', candidatureUuid: CANDIDATURE_ALICE })
    })

    it.each([
      ['MotifRefusModifie', {}, 'motif de refus'],
      ['ConversationCreee', { id: CONVERSATION_UUID }, 'fil de discussion'],
      ['MessageCree', { related_type: 'conversation', related_id: CONVERSATION_UUID }, 'message'],
      ['DocumentAjoute', {}, 'document'],
    ] as const)('leaves the candidat of %s without a link, since the line has one', (event_name, details, linked) => {
      const parts = activityPhrase({ ...ACTIVITE, event_name, details }, 'recrutement', MOTIF_LABELS)

      expect(parts?.filter(part => part.link).map(part => part.text)).toEqual([linked])
      expect(parts?.map(part => part.text)).toContain('Alice Dupont')
    })

    it('names the candidat moved from one etape to another', () => {
      expect(phrase({ event_name: 'CandidatureEtapeModifiee', details: { name: 'Entretien', old_name: 'Pré-qualification' } }, 'recrutement'))
        .toBe('a déplacé [Alice Dupont] de [Pré-qualification] vers [Entretien]')
    })

    it('names the candidat refused and the one whose motif changed', () => {
      expect(phrase({ event_name: 'CandidatureEtapeModifiee', details: { name: 'Refus', old_name: 'Entretien', rejection_reason: 'autre' } }, 'recrutement'))
        .toBe('a déplacé [Alice Dupont] d\'[Entretien] vers [Refus] pour le motif «\u00A0Autre\u00A0»')
      expect(phrase({ event_name: 'MotifRefusModifie', details: { rejection_reason: 'autre', old_rejection_reason: 'experience_insuffisante' } }, 'recrutement'))
        .toBe('a remplacé le [motif de refus] «\u00A0Expérience insuffisante\u00A0» par «\u00A0Autre\u00A0» pour [Alice Dupont]')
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

    it('says a member revoked was removed from the whole organisme', () => {
      expect(phrase({ event_name: 'AgentRecrutementRevoque', membre_prenom: 'Abbu', membre_nom: 'Daï', details: { cause: 'revocation' } }, 'recrutement'))
        .toBe('a retiré [Abbu Daï] de l\'organisme')
    })

    it('says who loses a tag deleted from the organisme', () => {
      const deleted: Partial<Activity> = { membre_prenom: 'Abbu', membre_nom: 'Daï', details: { name: 'Expert', cause: 'suppression' } }

      expect(phrase({ ...deleted, event_name: 'CandidatureEtiquetteRetiree' }, 'recrutement')).toBe('a supprimé l\'étiquette [Expert], retirée d\'[Alice Dupont]')
      expect(phrase({ ...deleted, event_name: 'NoteEtiquetteRetiree' }, 'recrutement')).toBe('a supprimé l\'étiquette [Expert], retirée d\'une note sur [Alice Dupont]')
      expect(phrase({ ...deleted, event_name: 'AgentRecrutementEtiquetteRetiree' }, 'recrutement')).toBe('a supprimé l\'étiquette [Expert], retirée d\'[Abbu Daï]')
    })

    it('names the candidat as the recipient of an agent, not of their own message', () => {
      const message: Partial<Activity> = { event_name: 'MessageCree', conversation_subject: 'Entretien' }

      expect(phrase(message, 'recrutement')).toBe('a envoyé un [message] à [Alice Dupont] dans le fil «\u00A0Entretien\u00A0»')
      expect(phrase({ ...message, actor_type: 'candidat' }, 'recrutement')).toBe('a envoyé un [message] dans le fil «\u00A0Entretien\u00A0»')
    })

    it('names the candidat of a conversation opened, of a document and of a note', () => {
      expect(phrase({ event_name: 'ConversationCreee', conversation_subject: 'Entretien' }, 'recrutement')).toBe('a ouvert le [fil] «\u00A0Entretien\u00A0» avec [Alice Dupont]')
      expect(phrase({ event_name: 'DocumentAjoute', document_name: 'cv.pdf' }, 'recrutement')).toBe('a ajouté le document [cv.pdf] à [Alice Dupont]')
      expect(phrase({ event_name: 'NoteAjoutee' }, 'recrutement')).toBe('a ajouté une note sur [Alice Dupont]')
    })

    it.each([
      ['CandidatureEtiquettePosee', { name: 'Expert' }, 'a ajouté l\'étiquette [Expert] à [Alice Dupont]'],
      ['NoteEtiquettePosee', { name: 'Expert' }, 'a ajouté l\'étiquette [Expert] à une note sur [Alice Dupont]'],
      ['AgentRecrutementAjoute', { role: 'recruteur' }, 'a ajouté [Abbu Daï] comme Recruteur'],
      ['AgentRecrutementReintegre', { role: 'recruteur' }, 'a réintégré [Abbu Daï] comme Recruteur'],
      ['AgentRecrutementRoleModifie', { role: 'recruteur', old_role: 'contributeur' }, 'a passé [Abbu Daï] de Contributeur à Recruteur'],
      ['AgentRecrutementEtiquettePosee', { name: 'BRH' }, 'a attribué l\'étiquette [BRH] à [Abbu Daï]'],
      ['EtapeAjoutee', { name: 'Test' }, 'a ajouté l\'étape «\u00A0[Test]\u00A0»'],
      ['EtapeSupprimee', { name: 'Test' }, 'a supprimé l\'étape «\u00A0[Test]\u00A0»'],
      ['EtapeReordonnee', { name: 'Test' }, 'a déplacé l\'étape «\u00A0[Test]\u00A0»'],
      ['RecrutementEtapesReinitialisees', {}, 'a réinitialisé le [processus] du recrutement'],
    ] as const)('describes %s', (event_name, details, expected) => {
      expect(phrase({ event_name, details, membre_prenom: 'Abbu', membre_nom: 'Daï' }, 'recrutement')).toBe(expected)
    })

    it('mentions a candidat whose name is unknown', () => {
      const unnamed: Partial<Activity> = { candidat_prenom: '', candidat_nom: '' }

      expect(phrase({ ...unnamed, event_name: 'MessageCree' }, 'recrutement')).toBe('a envoyé un [message] à un candidat')
      expect(phrase({ ...unnamed, event_name: 'MotifRefusModifie' }, 'recrutement')).toBe('a modifié le [motif de refus] d\'un candidat')
    })

    it('names a member that can no longer be found', () => {
      expect(phrase({ event_name: 'AgentRecrutementRevoque' }, 'recrutement')).toBe('a retiré un membre de l\'équipe')
    })

    it.each([
      ['EtapeRenommee', { name: 'Entretien RH', old_name: 'Entretien' }],
      ['EtapeSupprimee', { name: 'Test technique' }],
      ['RecrutementEtapesReinitialisees', {}],
    ] as const)('leads %s to the process of its recrutement', (event_name, details) => {
      expect(link({ event_name, details, object_type: 'recrutement', object_id: RECRUTEMENT_UUID }, 'recrutement'))
        .toEqual({ target: 'recrutementEtapes', recrutementUuid: RECRUTEMENT_UUID })
    })

    it('quotes the former and new names of a renamed etape', () => {
      expect(phrase({ event_name: 'EtapeRenommee', details: { name: 'Entretien RH', old_name: 'Entretien' } }, 'recrutement'))
        .toBe('a renommé l\'étape «\u00A0[Entretien]\u00A0» en «\u00A0[Entretien RH]\u00A0»')
    })
  })

  describe('in the organisme history', () => {
    it.each([
      ['OrganismeModifie', {}, 'a modifié l\'organisme'],
      ['OrganismeEtapesInitialises', {}, 'a initialisé les [étapes de recrutement]'],
      ['AgentOrganismeRoleAttache', { role: 'agent' }, 'a ajouté [Alice Solhiac] à l\'organisme comme Agent'],
      ['AgentOrganismeRoleRevoque', {}, 'a révoqué [Alice Solhiac]'],
      ['TagModifie', { name: 'Expert senior', old_name: 'Expert' }, 'a renommé l\'étiquette [Expert] en [Expert senior]'],
      ['TagSupprime', { name: 'Expert' }, 'a supprimé l\'étiquette [Expert]'],
    ] as const)('describes %s', (event_name, details, expected) => {
      expect(phrase({ event_name, details, membre_prenom: 'Alice', membre_nom: 'Solhiac' }, 'organisme')).toBe(expected)
    })

    it('elides the preposition before a former role starting with a vowel', () => {
      expect(phrase({ event_name: 'AgentOrganismeRoleModifie', membre_prenom: 'Alice', membre_nom: 'Solhiac', details: { role: 'superviseur', old_role: 'agent' } }, 'organisme'))
        .toBe('a passé [Alice Solhiac] d\'Agent à Superviseur')
    })

    it('leaves the revocation and the deletion of a tag to their own lines', () => {
      const membre: Partial<Activity> = { membre_prenom: 'Abbu', membre_nom: 'Daï' }

      expect(phrase({ ...membre, event_name: 'AgentRecrutementRevoque', details: { cause: 'revocation' } }, 'organisme')).toBe('a retiré [Abbu Daï] de l\'équipe')
      expect(phrase({ ...membre, event_name: 'AgentRecrutementEtiquetteRetiree', details: { name: 'BRH', cause: 'suppression' } }, 'organisme')).toBe('a retiré l\'étiquette [BRH] d\'[Abbu Daï]')
    })

    it('lists the fields of the organisme that changed', () => {
      expect(phrase({ event_name: 'OrganismeModifie', details: { changed_fields: ['nom'] } }, 'organisme'))
        .toBe('a modifié l\'organisme\u00A0: nom')
      expect(phrase({ event_name: 'OrganismeModifie', details: { changed_fields: ['nom', 'versant', 'gestion_ats'] } }, 'organisme'))
        .toBe('a modifié l\'organisme\u00A0: nom, versant, gestion des candidatures sur l\'outil')
    })

    it.each([
      ['AgentRecrutementAjoute', { role: 'recruteur' }, 'a ajouté [Abbu Daï] comme Recruteur dans le recrutement [Chargé de mission]'],
      ['AgentRecrutementRevoque', {}, 'a retiré [Abbu Daï] de l\'équipe du recrutement [Chargé de mission]'],
      ['EtapeAjoutee', { name: 'Test' }, 'a ajouté l\'étape «\u00A0[Test]\u00A0» dans le recrutement [Chargé de mission]'],
      ['RecrutementEtapesReinitialisees', {}, 'a réinitialisé le [processus] du recrutement [Chargé de mission]'],
    ] as const)('names the recrutement of %s', (event_name, details, expected) => {
      expect(phrase({ event_name, details, membre_prenom: 'Abbu', membre_nom: 'Daï', recrutement_title: 'Chargé de mission' }, 'organisme')).toBe(expected)
    })

    it.each([
      ['AgentRecrutementAjoute', { role: 'recruteur' }, ['recrutement']],
      ['EtapeAjoutee', { name: 'Test' }, ['recrutementEtapes', 'recrutement']],
    ] as const)('leads %s to its recrutement', (event_name, details, targets) => {
      const activity: Activity = { ...ACTIVITE, event_name, details, object_type: 'recrutement', object_id: RECRUTEMENT_UUID, recrutement_title: 'Chargé de mission' }

      expect(activityPhrase(activity, 'organisme', MOTIF_LABELS)?.flatMap(part => part.link ?? []))
        .toEqual(targets.map(target => ({ target, recrutementUuid: RECRUTEMENT_UUID })))
    })

    it('gives the category of a tag created', () => {
      expect(phrase({ event_name: 'TagCree', details: { name: 'Expert', category: 'candidature' } }, 'organisme'))
        .toBe('a créé l\'étiquette [Expert] (Candidature)')
    })

    it.each([
      ['EtapeAjoutee', { name: 'Contrôle financier' }, { target: 'organismeEtapes' }],
      ['OrganismeEtapesInitialises', {}, { target: 'organismeEtapes' }],
      ['TagCree', { name: 'Expert' }, { target: 'organismeTags' }],
      ['TagModifie', { name: 'Expert', old_color: 'bleu' }, { target: 'organismeTags' }],
      ['EtapeSupprimee', { name: 'Contrôle financier' }, undefined],
      ['TagSupprime', { name: 'Expert' }, undefined],
    ] as const)('leads %s to its page in the organisme, unless deleted', (event_name, details, expected) => {
      expect(link({ event_name, details, object_type: 'organisme' }, 'organisme')).toEqual(expected)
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
