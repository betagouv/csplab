export const ACTIVITY_LABELS = {
  CandidatureRecue: 'Candidature reçue',
  CandidatureEtapeModifiee: 'Étape modifiée',
  NoteAjoutee: 'Note ajoutée',
  NoteEditee: 'Note modifiée',
  NoteSupprimee: 'Note supprimée',
} as const

export type ActivityEventName = keyof typeof ACTIVITY_LABELS

export const ACTIVITY_ICONS = {
  CandidatureRecue: 'ri:inbox-2-line',
  CandidatureEtapeModifiee: 'ri:arrow-left-right-line',
  NoteAjoutee: 'ri:sticky-note-line',
  NoteEditee: 'ri:edit-line',
  NoteSupprimee: 'ri:delete-bin-line',
} as const satisfies Record<ActivityEventName, string>

export const DEFAULT_ACTIVITY = { label: 'Activité', icon: 'ri:history-line' }
