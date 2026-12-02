// Droits sur les offres d'emploi, séparés du type d'utilisateur (retour PO, Alice 02/12/2026) : un agent peut créer
// les offres, les publier, ou les deux, indépendamment. L'application n'a que deux rôles (superviseur, agent) : le
// temps que le proto est affiché, on ajoute à ses listes un rôle par combinaison (« agent-creer », « agent-publier »,
// « agent-creer-publier »), choisi par le tableau comparatif (`ComparatifTypes.vue`) et affiché dans la colonne
// « Type d'utilisateur ». Puis on remet les listes à l'origine. Le code de l'application n'est pas modifié.
// Même exception à la règle d'import que `colonnes.ts` (à voir avec Lucas, consigné dans NOTES.md).

// eslint-disable-next-line no-restricted-imports -- proto : ajoute des rôles aux listes de l'application, voir plus haut
import { ROLE_LABELS, ROLE_OPTIONS } from '@/features/organismes/constants/organisme'

export interface DroitsOffres { creer: boolean, publier: boolean }

/** Rôle de l'application qui porte le type et les droits sur les offres. */
export function roleDe(type: 'superviseur' | 'agent', droits: DroitsOffres): string {
  if (type === 'superviseur') {
    return 'superviseur'
  }
  return ['agent', droits.creer && 'creer', droits.publier && 'publier'].filter(Boolean).join('-')
}

export function droitsDe(role: string): DroitsOffres {
  return { creer: role.includes('creer'), publier: role.includes('publier') }
}

const ROLES_OFFRES = [
  { value: 'agent-creer', label: 'Agent · crée les offres' },
  { value: 'agent-publier', label: 'Agent · publie les offres' },
  { value: 'agent-creer-publier', label: 'Agent · crée et publie les offres' },
]

export function appliquerRoles(): () => void {
  const options = ROLE_OPTIONS as { value: string, label: string, hint?: string }[]
  const libelles = ROLE_LABELS as Record<string, string>
  for (const r of ROLES_OFFRES) {
    if (!options.some(o => o.value === r.value)) {
      options.push({ ...r })
    }
    libelles[r.value] = r.label
  }
  return () => {
    for (const r of ROLES_OFFRES) {
      const i = options.findIndex(o => o.value === r.value)
      if (i >= 0) {
        options.splice(i, 1)
      }
      delete libelles[r.value]
    }
  }
}
