// Pont entre la publication et la préparation du recrutement (demande d'Alice, validé le 30/11/2026). Après « Valider la publication » : une page « Votre offre est en ligne » propose deux points à
// vérifier (étapes ; responsable et équipe, réunis car ils sont sur le même écran : retour PO, 01/12/2026), rien n'est obligatoire. Tant qu'ils ne sont pas faits ou masqués, le vrai
// écran du recrutement montre un bouton compact « Préparer le recrutement » sur la ligne du titre.

import type { Offre } from './store'

export type PointPreparation = 'etapes' | 'equipe'

export interface Point {
  id: PointPreparation
  titre: string
  icone: string
  fait: boolean
  /** Ce qui est en place aujourd'hui (pré-rempli par défaut). */
  etat: string
  /** Ce qu'on invite à faire. */
  invitation: string
  action: string
}

export function points(o: Offre): Point[] {
  const p = o.preparation ?? {}
  return [
    {
      id: 'etapes',
      titre: 'Étapes de recrutement',
      icone: 'ri:route-line',
      fait: Boolean(p.etapes),
      etat: p.etapes ? 'Étapes vérifiées' : 'Les étapes du modèle de votre organisme',
      invitation: 'Ajustez-les à ce poste : entretiens, tests, visite…',
      action: p.etapes ? 'Revoir les étapes' : 'Vérifier les étapes',
    },
    {
      id: 'equipe',
      titre: 'Responsable et équipe de recrutement',
      icone: 'ri:team-line',
      fait: Boolean(p.equipe),
      etat: p.equipe ? 'Responsable et équipe vérifiés' : 'Vous êtes responsable, seul·e dans l\'équipe pour l\'instant',
      invitation: 'Ajoutez un co-responsable et les personnes qui évalueront les candidatures.',
      action: p.equipe ? 'Revoir l\'équipe' : 'Compléter l\'équipe',
    },
  ]
}

/** Le bouton compact s'affiche tant qu'un point reste à faire et qu'on ne l'a pas masqué. */
export function aProposer(o: Offre | undefined): boolean {
  return Boolean(o?.preparation && !o.preparation.masquee && points(o).some(x => !x.fait))
}
