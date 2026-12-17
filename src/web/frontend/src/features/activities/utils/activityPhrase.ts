import type { Activity, ActivityEventName } from '../types'

export interface ActivityPhrasePart {
  text: string
  strong?: boolean
}

type PhraseBuilder = (activity: Activity) => ActivityPhrasePart[]

const CAUSE_LABELS = {
  suppression: 'étiquette supprimée',
  revocation: 'compte révoqué',
} as const satisfies Record<NonNullable<Activity['details']['cause']>, string>

function startsWithVowel(word: string): boolean {
  return /^[aeiouàâäéèêëîïôöùûü]/i.test(word)
}

function preposition(name: string): string {
  return startsWithVowel(name) ? 'd\'' : 'de '
}

function strong(text: string): ActivityPhrasePart {
  return { text, strong: true }
}

function causeParts(activity: Activity): ActivityPhrasePart[] {
  const { cause } = activity.details
  return cause ? [{ text: ` — ${CAUSE_LABELS[cause]}` }] : []
}

function tagChange(verb: string, activity: Activity, complement = ''): ActivityPhrasePart[] {
  const { name } = activity.details
  const tagParts = name ? [{ text: `${verb} l'étiquette ` }, strong(name)] : [{ text: `${verb} une étiquette` }]
  return [...tagParts, ...(complement ? [{ text: complement }] : []), ...causeParts(activity)]
}

function etapeChange(activity: Activity): ActivityPhrasePart[] {
  const { name, old_name: oldName } = activity.details
  const origin = oldName ? [{ text: ` ${preposition(oldName)}` }, strong(oldName)] : []
  const destination = name ? [{ text: ' vers ' }, strong(name)] : []
  return [{ text: 'a déplacé la candidature' }, ...origin, ...destination]
}

const PHRASES: Partial<Record<ActivityEventName, PhraseBuilder>> = {
  CandidatureEtapeModifiee: etapeChange,
  MotifRefusModifie: () => [{ text: 'a modifié le motif de refus' }],
  ConversationCreee: () => [{ text: 'a ouvert le fil de discussion' }],
  MessageCree: () => [{ text: 'a envoyé un message' }],
  NoteAjoutee: () => [{ text: 'a ajouté une note' }],
  NoteEditee: () => [{ text: 'a modifié une note' }],
  NoteSupprimee: () => [{ text: 'a supprimé une note' }],
  NotePartagee: () => [{ text: 'a passé une note personnelle en note d\'équipe' }],
  DocumentAjoute: () => [{ text: 'a ajouté un document' }],
  CandidatureEtiquettePosee: activity => tagChange('a ajouté', activity),
  CandidatureEtiquetteRetiree: activity => tagChange('a retiré', activity),
  NoteEtiquettePosee: activity => tagChange('a ajouté', activity, ' à une note'),
  NoteEtiquetteRetiree: activity => tagChange('a retiré', activity, ' d\'une note'),
}

export function activityPhrase(activity: Activity): ActivityPhrasePart[] | null {
  return PHRASES[activity.event_name]?.(activity) ?? null
}
