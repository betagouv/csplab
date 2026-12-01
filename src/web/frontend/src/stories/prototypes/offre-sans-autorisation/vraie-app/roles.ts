// Troisième type d'utilisateur, « Agent rédacteur » (Alice, 01/12/2026) : un agent qui crée et publie les offres.
// L'application n'a que deux rôles (superviseur, agent) : le temps que le proto est affiché, on ajoute ce rôle à ses
// listes (choix du formulaire, libellés du tableau), puis on les remet à l'origine. Le code de l'application n'est pas
// modifié. Même exception à la règle d'import que `colonnes.ts` (à voir avec Lucas, consigné dans NOTES.md).

// eslint-disable-next-line no-restricted-imports -- proto : ajoute un rôle aux listes de l'application, voir plus haut
import { ROLE_LABELS, ROLE_OPTIONS } from '@/features/organismes/constants/organisme'

const REDACTEUR = {
  value: 'redacteur',
  label: 'Agent rédacteur',
  hint: 'Participe aux recrutements, crée et publie les offres d\'emploi.',
}

export function appliquerRoles(): () => void {
  const options = ROLE_OPTIONS as { value: string, label: string, hint?: string }[]
  const libelles = ROLE_LABELS as Record<string, string>
  if (!options.some(o => o.value === REDACTEUR.value)) {
    options.push(REDACTEUR)
  }
  libelles[REDACTEUR.value] = REDACTEUR.label
  return () => {
    const i = options.findIndex(o => o.value === REDACTEUR.value)
    if (i >= 0) {
      options.splice(i, 1)
    }
    delete libelles[REDACTEUR.value]
  }
}
