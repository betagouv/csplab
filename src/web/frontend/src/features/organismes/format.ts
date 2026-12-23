import type { Role } from './types'
import { ORGANISME_ROLE_LABELS } from '@/features/agents/constants/agent'

export function formatAgentRole(role: Role): string {
  return ORGANISME_ROLE_LABELS[role]
}
