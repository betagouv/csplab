import type { RecrutementRole } from './types'
import { RECRUTEMENT_ROLE_LABELS } from '@/features/agents/constants/agent'

export function formatRecrutementRole(role: RecrutementRole): string {
  return RECRUTEMENT_ROLE_LABELS[role] ?? role
}
