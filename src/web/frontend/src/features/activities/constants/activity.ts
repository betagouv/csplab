import type { ActivityEventName } from '../types'

const ADDED_ICON = 'ri:add-line'
const EDITED_ICON = 'ri:edit-line'
const REMOVED_ICON = 'ri:delete-bin-line'

export const ACTIVITY_ICONS: Partial<Record<ActivityEventName, string>> = {
  CandidatureEtapeModifiee: 'ri:arrow-left-right-line',
  MotifRefusModifie: EDITED_ICON,
  ConversationCreee: 'ri:chat-new-line',
  MessageCree: 'ri:message-2-line',
  NoteAjoutee: ADDED_ICON,
  NoteEditee: EDITED_ICON,
  NoteSupprimee: REMOVED_ICON,
  NotePartagee: 'ri:team-line',
  DocumentAjoute: ADDED_ICON,
  CandidatureEtiquettePosee: ADDED_ICON,
  CandidatureEtiquetteRetiree: REMOVED_ICON,
  NoteEtiquettePosee: ADDED_ICON,
  NoteEtiquetteRetiree: REMOVED_ICON,
}

export const DEFAULT_ACTIVITY_ICON = 'ri:history-line'

export const DEFAULT_ACTIVITY_PHRASE = 'a effectué une action'
