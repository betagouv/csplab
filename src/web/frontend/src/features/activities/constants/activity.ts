import type { ActivityEventName } from '../types'

export const ACTIVITY_LABELS = {
  CandidatureEtapeModifiee: 'Étape modifiée',
  NoteAjoutee: 'Note ajoutée',
  NoteEditee: 'Note modifiée',
  NoteSupprimee: 'Note supprimée',
} as const satisfies Partial<Record<ActivityEventName, string>>

export type LabelledEventName = keyof typeof ACTIVITY_LABELS

export const ACTIVITY_ICONS = {
  CandidatureEtapeModifiee: 'ri:arrow-left-right-line',
  NoteAjoutee: 'ri:sticky-note-line',
  NoteEditee: 'ri:edit-line',
  NoteSupprimee: 'ri:delete-bin-line',
} as const satisfies Record<LabelledEventName, string>

export const DEFAULT_ACTIVITY = { label: 'Activité', icon: 'ri:history-line' }
