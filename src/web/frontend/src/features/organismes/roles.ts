import type { AgentRoles, OffreRole, Role } from './types'

export function toAgentRoles(role: Role, offreRole: OffreRole): AgentRoles {
  return role === 'agent' ? { role, offre_role: offreRole } : { role }
}
