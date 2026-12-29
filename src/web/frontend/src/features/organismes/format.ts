import type { AgentRoles, SoleResponsableRecrutement } from './types'
import { ORGANISME_ROLE_LABELS } from '@/features/agents/constants/agent'

export function formatAgentRole({ role, offre_role }: AgentRoles): string {
  const label = ORGANISME_ROLE_LABELS[role]
  switch (offre_role) {
    case 'redacteur':
      return `${label} · rédige les offres`
    case 'publicateur':
      return `${label} · rédige et publie les offres`
    default:
      return label
  }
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
