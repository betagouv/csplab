import type { Role, SoleResponsableRecrutement } from './types'
import { ORGANISME_ROLE_LABELS } from '@/features/agents/constants/agent'

export function formatAgentRole(role: Role): string {
  return ORGANISME_ROLE_LABELS[role]
}

export function formatSoleResponsableWarning(agentLabel: string, recrutements: SoleResponsableRecrutement[]): string | null {
  const titles = recrutements.map(recrutement => recrutement.title)
  if (titles.length === 0) {
    return null
  }
  if (titles.length === 1) {
    return `${agentLabel} est le seul responsable du recrutement ${titles[0]}. Il n'aura plus de responsable.`
  }
  return `${agentLabel} est le seul responsable de ${titles.length} recrutements : ${titles.join(', ')}. Ils n'auront plus de responsable.`
}
