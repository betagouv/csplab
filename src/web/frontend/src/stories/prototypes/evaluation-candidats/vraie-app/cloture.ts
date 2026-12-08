// Clôture d'un recrutement (Alice, 04/12/2026, ticket betagouv/csplab#2455), parcours « D » : clôture guidée (bilan,
// retrait de l'offre, « Rouvrir ») et clôture suggérée (bandeau). Règles du ticket :
// - une candidature est « en cours » si elle n'est ni en refus ni à l'étape de recrutement ;
// - s'il y a au moins un candidat retenu, les candidatures en cours passent en refus à la clôture (le candidat voit
//   « Non retenue ») ; sinon elles restent à leur étape (le candidat voit « Ce recrutement est terminé ») ;
// - aucun message n'est envoyé, la clôture n'est jamais bloquée ;
// - ensuite, plus aucun changement d'étape (droit retiré dans `donnees.ts`) ; messagerie, notes et étiquettes restent.
// Pas modélisés : la candidature retirée par le candidat, ce que voit le candidat, l'historique de chaque candidature.

import type { Offre } from '../variants/mvp/store'
import { archiverOffre, aujourdhui, journal, maintenant, sauvegarder } from '../variants/mvp/store'
import { publicationTerminee } from '../variants/mvp/suivi'
import { candidaturesDe, changerEtape, ETAPES } from './candidatures'
import { uuidDe } from './donnees'

export interface Bilan { retenus: number, postes: number, enCours: number, refusees: number }

export function bilan(o: Offre): Bilan {
  const liste = candidaturesDe(uuidDe(o.id), o)
  return {
    retenus: liste.filter(c => c.etape.categorie === 'ACCEPTE').length,
    // Postes ouverts : à comparer aux candidats retenus (retours PO, 04/12/2026).
    postes: Number(o.nbPostes) || 1,
    enCours: liste.filter(c => c.etape.categorie === 'ENTREE' || c.etape.categorie === 'EN_COURS').length,
    refusees: liste.filter(c => c.etape.categorie === 'REFUS').length,
  }
}

/**
 * Clôt le recrutement et archive toujours l'offre (retours PO, 04/12/2026) : retirée de Choisir le Service Public si elle
 * était encore en ligne, sans option pour la garder.
 */
export function clore(o: Offre) {
  const b = bilan(o)
  if (b.retenus && b.enCours) {
    const refus = ETAPES.find(e => e.categorie === 'REFUS')!
    const liste = candidaturesDe(uuidDe(o.id), o)
    changerEtape(refus.uuid, liste.filter(c => c.etape.categorie === 'ENTREE' || c.etape.categorie === 'EN_COURS').map(c => c.uuid))
  }
  const archiver = o.etat !== 'archivee'
  o.recrutementClos = { le: aujourdhui(), offreArchivee: archiver }
  journal(o, 'Recrutement clos')
  if (archiver) {
    archiverOffre(o)
  }
  sauvegarder()
}

/**
 * Rouvrir (variante B) : les candidatures peuvent de nouveau changer d'étape ; celles passées en refus y restent. Une
 * offre archivée par la clôture revient hors ligne : on choisit ensuite de la remettre en ligne.
 */
export function rouvrir(o: Offre) {
  if (o.recrutementClos?.offreArchivee && o.etat === 'archivee') {
    o.etat = 'retiree'
    o.archiveeLe = undefined
    o.retireeLe = o.retireeLe ?? maintenant()
  }
  o.recrutementClos = undefined
  journal(o, 'Recrutement rouvert')
  sauvegarder()
}

/**
 * Bandeau du recrutement en cours (variante C, Alice 04/12/2026) :
 * - offre hors ligne (en pause, ou publication terminée) : information seule, sans bouton ; « Clore le recrutement »
 *   reste dans le menu « … » ;
 * - sinon, un candidat à l'étape de recrutement : suggestion de clore, avec le bouton.
 */
export interface Bandeau { titre?: string, texte: string, clore: boolean }

export function bandeauRecrutement(o: Offre): Bandeau | undefined {
  if (o.recrutementClos) {
    return undefined
  }
  if (o.etat === 'retiree') {
    return {
      titre: 'Offre hors ligne',
      texte: publicationTerminee(o) ? 'L\'offre est arrivée en fin de publication.' : 'La publication de l\'offre a été mise en pause.',
      clore: false,
    }
  }
  if (bilan(o).retenus) {
    return { texte: 'Un candidat est à l\'étape de recrutement. Si le poste est pourvu, vous pouvez clore le recrutement.', clore: true }
  }
  return undefined
}
