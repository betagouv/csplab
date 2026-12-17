import type { ActivityEventName } from '../types'

export const ACTIVITIES_PAGE_SIZE = 50

const CANDIDATURE_ETAPE_ICON = 'ri:arrow-left-right-line'
const MESSAGE_ICON = 'ri:message-2-line'
const NOTE_ICON = 'ri:draft-line'
const TAG_ICON = 'ri:bookmark-line'

export const ACTIVITY_ICONS: Partial<Record<ActivityEventName, string>> = {
  CandidatureEtapeModifiee: CANDIDATURE_ETAPE_ICON,
  MotifRefusModifie: CANDIDATURE_ETAPE_ICON,
  ConversationCreee: MESSAGE_ICON,
  MessageCree: MESSAGE_ICON,
  NoteAjoutee: NOTE_ICON,
  NoteEditee: NOTE_ICON,
  NoteSupprimee: NOTE_ICON,
  NotePartagee: NOTE_ICON,
  NoteUnshared: NOTE_ICON,
  DocumentAjoute: NOTE_ICON,
  CandidatureEtiquettePosee: TAG_ICON,
  CandidatureEtiquetteRetiree: TAG_ICON,
  NoteEtiquettePosee: TAG_ICON,
  NoteEtiquetteRetiree: TAG_ICON,
}

export const DEFAULT_ACTIVITY_ICON = 'ri:history-line'

export const DEFAULT_ACTIVITY_PHRASE = 'a effectué une action'
