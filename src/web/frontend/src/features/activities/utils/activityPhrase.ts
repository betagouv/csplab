import type { Activity, ActivityEventName } from '../types'
import { prepositionOf, quote } from '@/utils/format'

export interface ActivityPhrasePart {
  text: string
  strong?: boolean
}

type PhraseBuilder = (activity: Activity) => ActivityPhrasePart[]

function strong(text: string): ActivityPhrasePart {
  return { text, strong: true }
}

function tagChange(verb: string, activity: Activity, complement = ''): ActivityPhrasePart[] {
  const { name } = activity.details
  const tagParts = name ? [{ text: `${verb} l'étiquette ` }, strong(name)] : [{ text: `${verb} une étiquette` }]
  return [...tagParts, ...(complement ? [{ text: complement }] : [])]
}

function tagRemoval(activity: Activity, complement = ''): ActivityPhrasePart[] {
  return activity.details.cause === 'suppression'
    ? tagChange('a supprimé', activity, ' de l\'organisme')
    : tagChange('a retiré', activity, complement)
}

function etapeChange(activity: Activity): ActivityPhrasePart[] {
  const { name, old_name: oldName } = activity.details
  const origin = oldName ? [{ text: ` ${prepositionOf(oldName)}` }, strong(oldName)] : []
  const destination = name ? [{ text: ' vers ' }, strong(name)] : []
  return [{ text: 'a déplacé la candidature' }, ...origin, ...destination]
}

function noteChange(verb: string): PhraseBuilder {
  return ({ details }) => [{ text: `${verb} une note${details.is_private ? ' personnelle' : ''}` }]
}

const PHRASES: Partial<Record<ActivityEventName, PhraseBuilder>> = {
  CandidatureEtapeModifiee: etapeChange,
  MotifRefusModifie: () => [{ text: 'a modifié le motif de refus' }],
  ConversationCreee: ({ conversation_subject: subject }) => [{ text: `a ouvert le fil ${subject ? quote(subject) : 'de discussion'}` }],
  MessageCree: ({ conversation_subject: subject }) => [{ text: `a envoyé un message${subject ? ` dans le fil ${quote(subject)}` : ''}` }],
  NoteAjoutee: noteChange('a ajouté'),
  NoteEditee: noteChange('a modifié'),
  NoteSupprimee: noteChange('a supprimé'),
  NotePartagee: () => [{ text: 'a passé une note personnelle en note d\'équipe' }],
  NoteUnshared: () => [{ text: 'a passé une note d\'équipe en note personnelle' }],
  DocumentAjoute: ({ document_name: name }) => name ? [{ text: 'a ajouté le document ' }, strong(name)] : [{ text: 'a ajouté un document' }],
  CandidatureEtiquettePosee: activity => tagChange('a ajouté', activity),
  CandidatureEtiquetteRetiree: activity => tagRemoval(activity),
  NoteEtiquettePosee: activity => tagChange('a ajouté', activity, ' à une note'),
  NoteEtiquetteRetiree: activity => tagRemoval(activity, ' d\'une note'),
}

export function activityPhrase(activity: Activity): ActivityPhrasePart[] | null {
  return PHRASES[activity.event_name]?.(activity) ?? null
}
