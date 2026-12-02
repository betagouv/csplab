// Données fictives du prototype « Refus de candidature » (Alice, 02/12/2026) : un recrutement, ses candidatures en
// trois colonnes, les motifs de refus (internes) et les modèles de message de l'organisme.

import { computed, reactive } from 'vue'

export const ORGANISME = 'DREAL Occitanie'
export const OFFRE = 'Gestionnaire de paie — renfort contractuels'

export type Colonne = 'reception' | 'entretien' | 'refus'

/** Ce qui est parti au candidat après le refus : un message, ou rien encore. */
export type Prevenu = 'message' | 'non'

export interface Candidature {
  id: string
  prenom: string
  nom: string
  colonne: Colonne
  depuis: string
  prevenu?: Prevenu
  motif?: string
}

export const COLONNES: { id: Colonne, nom: string, statut: string, couleur: string }[] = [
  { id: 'reception', nom: 'Réception des candidatures', statut: 'À traiter', couleur: 'var(--border-default-grey)' },
  { id: 'entretien', nom: 'Entretien', statut: 'En cours', couleur: 'var(--border-default-blue-france)' },
  { id: 'refus', nom: 'Refus', statut: 'Refusée', couleur: 'var(--border-default-red-marianne)' },
]

// Motifs : ceux de l'application, plus ceux qu'on entend côté fonction publique (à aligner avec la liste du MEF).
export const MOTIFS = [
  { value: 'experience', label: 'Expérience insuffisante' },
  { value: 'competences', label: 'Compétences techniques insuffisantes' },
  { value: 'statut', label: 'Statut ou corps non compatible avec le poste' },
  { value: 'autre-candidat', label: 'Un autre candidat a été retenu' },
  { value: 'desistement', label: 'Désistement du candidat' },
  { value: 'autre', label: 'Autre' },
]

export interface Modele {
  id: string
  nom: string
  objet: string
  corps: string
}

// Modèles réglés par l'organisme. {prenom}, {nom} et {offre} sont remplacés pour chaque candidat.
export const MODELES: Modele[] = [
  {
    id: 'dossier',
    nom: 'Refus après étude du dossier',
    objet: 'Votre candidature au poste « {offre} »',
    corps: 'Bonjour {prenom} {nom},\n\nNous vous remercions de l\'intérêt que vous portez à notre service et du temps consacré à votre candidature au poste « {offre} ».\n\nAprès une étude attentive de votre dossier, nous avons le regret de vous informer que nous ne pouvons pas y donner une suite favorable.\n\nNous vous souhaitons pleine réussite dans vos recherches.\n\nLe service des ressources humaines',
  },
  {
    id: 'entretien',
    nom: 'Refus après entretien',
    objet: 'Suite à notre entretien — poste « {offre} »',
    corps: 'Bonjour {prenom} {nom},\n\nNous vous remercions pour l\'entretien que vous nous avez accordé pour le poste « {offre} ».\n\nAprès réflexion, nous avons retenu une autre candidature, dont le profil correspond davantage aux besoins du service.\n\nNous conservons vos coordonnées et vous souhaitons pleine réussite dans la suite de votre parcours.\n\nLe service des ressources humaines',
  },
  {
    id: 'pourvu',
    nom: 'Poste pourvu',
    objet: 'Le poste « {offre} » est pourvu',
    corps: 'Bonjour {prenom} {nom},\n\nNous vous informons que le poste « {offre} » a été pourvu.\n\nNous vous remercions de votre candidature et vous invitons à consulter nos autres offres sur Choisir le service public.\n\nLe service des ressources humaines',
  },
]

export function remplir(texte: string, c: Pick<Candidature, 'prenom' | 'nom'>): string {
  return texte.replaceAll('{prenom}', c.prenom).replaceAll('{nom}', c.nom).replaceAll('{offre}', OFFRE)
}

/** Modèle proposé d'office selon la colonne d'où vient la candidature. */
export function modeleConseille(candidatures: Candidature[]): string {
  return candidatures.some(c => c.colonne === 'entretien') ? 'entretien' : 'dossier'
}

const DEPART: Candidature[] = [
  { id: 'c1', prenom: 'Emma', nom: 'Mercier', colonne: 'reception', depuis: 'aujourd\'hui' },
  { id: 'c2', prenom: 'Yanis', nom: 'Masson', colonne: 'reception', depuis: 'il y a 1 jour' },
  { id: 'c3', prenom: 'Chloé', nom: 'Dumas', colonne: 'reception', depuis: 'il y a 3 jours' },
  { id: 'c4', prenom: 'Hugo', nom: 'Lambert', colonne: 'reception', depuis: 'il y a 4 jours' },
  { id: 'c5', prenom: 'Léa', nom: 'Nicolas', colonne: 'entretien', depuis: 'il y a 6 jours' },
  { id: 'c6', prenom: 'Karim', nom: 'Blanc', colonne: 'entretien', depuis: 'il y a 7 jours' },
  { id: 'c7', prenom: 'Nathan', nom: 'Henry', colonne: 'entretien', depuis: 'il y a 10 jours' },
  { id: 'c8', prenom: 'Manon', nom: 'Girard', colonne: 'refus', depuis: 'il y a 9 jours', prevenu: 'message', motif: 'experience' },
]

/** État d'une démo : chaque story a le sien, remis à zéro à l'ouverture. */
export function useRecrutement() {
  const candidatures = reactive<Candidature[]>(DEPART.map(c => ({ ...c })))
  const parColonne = computed(() => Object.fromEntries(COLONNES.map(col => [col.id, candidatures.filter(c => c.colonne === col.id)])) as Record<Colonne, Candidature[]>)

  function refuser(ids: string[], motif: string, prevenu: Prevenu) {
    for (const c of candidatures) {
      if (ids.includes(c.id)) {
        Object.assign(c, { colonne: 'refus', depuis: 'aujourd\'hui', motif, prevenu })
      }
    }
  }

  function marquerPrevenu(ids: string[]) {
    for (const c of candidatures) {
      if (ids.includes(c.id)) {
        c.prevenu = 'message'
      }
    }
  }

  return { candidatures, parColonne, refuser, marquerPrevenu }
}

export function nomComplet(c: Pick<Candidature, 'prenom' | 'nom'>): string {
  return `${c.prenom} ${c.nom}`
}
