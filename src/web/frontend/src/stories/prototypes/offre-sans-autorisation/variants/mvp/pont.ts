// Ce qui reste à préparer dans le recrutement après la publication (étapes ; responsable et équipe), affiché dans l'onglet
// « Recrutement » de la page de l'offre. Un point est fait quand on a ouvert son écran. Le bouton « Préparer le recrutement »
// et son panneau ont été retirés (Alice, 03/12/2026).

import type { Offre } from './store'

export type PointPreparation = 'etapes' | 'equipe'

export interface Point {
  id: PointPreparation
  titre: string
  fait: boolean
}

export function points(o: Offre): Point[] {
  const p = o.preparation ?? {}
  return [
    { id: 'etapes', titre: 'Étapes de recrutement', fait: Boolean(p.etapes) },
    { id: 'equipe', titre: 'Responsable et équipe de recrutement', fait: Boolean(p.equipe) },
  ]
}

/** La ligne « Reste à préparer » s'affiche pour une offre publiée dans le proto, tant qu'un point reste à faire. */
export function aProposer(o: Offre): boolean {
  return Boolean(o.preparation)
}
