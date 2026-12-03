// Droits sur les offres d'emploi, séparés du type d'utilisateur (retour PO, Alice 02/12/2026) : un agent peut rédiger
// les offres, ou les rédiger et les publier (publier suppose de pouvoir modifier), ou n'avoir aucun droit dessus. L'application n'a que deux rôles (superviseur, agent) : le
// temps que le proto est affiché, on ajoute à ses listes un rôle par niveau (« agent-creer », « agent-creer-publier »), choisi par le tableau comparatif (`ComparatifTypes.vue`) et affiché dans la colonne
// « Rôle dans l'organisme » (« Type d'utilisateur » dans l'application, renommée ici). Puis on remet les listes à l'origine. Le code de l'application n'est pas modifié.
// Même exception à la règle d'import que `colonnes.ts` (à voir avec Lucas, consigné dans NOTES.md).

// eslint-disable-next-line no-restricted-imports -- proto : renomme les colonnes de rôle, voir plus bas
import { EQUIPE_RECRUTEMENT_COLUMNS } from '@/features/equipe-recrutement/columns'
// eslint-disable-next-line no-restricted-imports -- proto : ajoute des rôles aux listes de l'application, voir plus haut
import { ORGANISME_AGENTS_COLUMNS } from '@/features/organismes/columns'
// eslint-disable-next-line no-restricted-imports -- proto : ajoute des rôles aux listes de l'application, voir plus haut
import { ROLE_LABELS, ROLE_OPTIONS } from '@/features/organismes/constants/organisme'

export interface DroitsOffres { creer: boolean, publier: boolean }

/** Rôle de l'application qui porte le type et les droits sur les offres. */
export function roleDe(type: 'superviseur' | 'agent', droits: DroitsOffres): string {
  if (type === 'superviseur') {
    return 'superviseur'
  }
  return droits.publier ? 'agent-creer-publier' : droits.creer ? 'agent-creer' : 'agent'
}

export function droitsDe(role: string): DroitsOffres {
  return { creer: role.includes('creer'), publier: role.includes('publier') }
}

const ROLES_OFFRES = [
  { value: 'agent-creer', label: 'Agent · rédige les offres' },
  { value: 'agent-creer-publier', label: 'Agent · rédige et publie les offres' },
]

// Les deux niveaux de rôle, nommés en tête de colonne (Alice et Marion, 03/12/2026).
const ENTETES = [
  { colonne: ORGANISME_AGENTS_COLUMNS.find(c => c.id === 'role'), proto: 'Rôle dans l\'organisme' },
  { colonne: EQUIPE_RECRUTEMENT_COLUMNS.find(c => c.id === 'role'), proto: 'Rôle dans le recrutement' },
]

export function appliquerRoles(): () => void {
  const entetes = ENTETES.map(({ colonne, proto }) => {
    const origine = colonne?.header
    if (colonne) {
      colonne.header = proto
      colonne.wrapHeader = true
    }
    return { colonne, origine }
  })
  const options = ROLE_OPTIONS as { value: string, label: string, hint?: string }[]
  const libelles = ROLE_LABELS as Record<string, string>
  for (const r of ROLES_OFFRES) {
    if (!options.some(o => o.value === r.value)) {
      options.push({ ...r })
    }
    libelles[r.value] = r.label
  }
  return () => {
    for (const { colonne, origine } of entetes) {
      if (colonne && origine !== undefined) {
        colonne.header = origine
      }
    }
    for (const r of ROLES_OFFRES) {
      const i = options.findIndex(o => o.value === r.value)
      if (i >= 0) {
        options.splice(i, 1)
      }
      delete libelles[r.value]
    }
  }
}
