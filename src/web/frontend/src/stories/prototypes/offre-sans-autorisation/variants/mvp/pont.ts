// Pont entre la publication et la préparation du recrutement (demande d'Alice, 30/11/2026), variante à comparer à la
// fenêtre de succès. Après « Valider la publication » : une page « Votre offre est en ligne » propose trois points à
// vérifier (étapes, responsable, équipe), rien n'est obligatoire. Tant qu'ils ne sont pas faits ou masqués, le vrai
// écran du recrutement montre un bouton compact « Préparer le recrutement » sur la ligne du titre.

import type { Offre } from './store'
import { ref } from 'vue'

/** Variante active : page de succès + bouton compact (story « 5 bis »). Sinon, la fenêtre de succès d'origine. */
export const pontActif = ref(false)

export type PointPreparation = 'etapes' | 'responsable' | 'equipe'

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
      id: 'responsable',
      titre: 'Responsable',
      icone: 'ri:shield-user-line',
      fait: true,
      etat: 'Vous êtes responsable de ce recrutement',
      invitation: 'Un co-responsable peut suivre les candidatures avec vous.',
      action: 'Ajouter un responsable',
    },
    {
      id: 'equipe',
      titre: 'Équipe de recrutement',
      icone: 'ri:team-line',
      fait: Boolean(p.equipe),
      etat: p.equipe ? 'Équipe vérifiée' : 'Personne d\'autre que vous pour l\'instant',
      invitation: 'Ajoutez les personnes qui évalueront les candidatures.',
      action: p.equipe ? 'Revoir l\'équipe' : 'Ajouter des membres',
    },
  ]
}

/** Le bouton compact s'affiche tant qu'un point reste à faire et qu'on ne l'a pas masqué. */
export function aProposer(o: Offre | undefined): boolean {
  return Boolean(o?.preparation && !o.preparation.masquee && points(o).some(x => !x.fait))
}
