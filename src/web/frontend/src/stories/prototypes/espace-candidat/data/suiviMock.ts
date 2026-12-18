// Données du suivi repris des maquettes Figma « Espace candidat ». Les intitulés et les compteurs
// sont ceux des maquettes ; les cartes que les maquettes comptent sans les montrer (une envoyée,
// trois archivées) viennent de espaceMock.ts.

// « Maintenant » figé pour que « aujourd'hui » et « hier » ne bougent pas d'un jour à l'autre.
export const MAINTENANT_SUIVI = new Date(2026, 11, 17, 10, 30)

const d = (mois: number, jour: number) => new Date(2026, mois - 1, jour, 9, 0)

export type StatutSuivi
  = | 'sauvegardee'
    | 'envoyee'
    | 'en_cours_examen'
    | 'proposition'
    | 'non_retenue'
    | 'offre_close'
    | 'retiree'

export interface Opportunite {
  id: string
  intitule: string
  organisme: string
  statut: StatutSuivi
  conversationsNonLues: number
  // Offre : date de sauvegarde. Candidature : dernière activité au sens de la spec (dépôt, changement
  // de statut, message reçu ou envoyé, retrait).
  derniereActivite: Date
}

export type CategorieId = 'toutes' | 'sauvegardees' | 'envoyees' | 'en_cours_examen' | 'proposition' | 'archivees'

export interface Categorie {
  id: CategorieId
  label: string
  statuts: StatutSuivi[]
}

export const categories: Categorie[] = [
  { id: 'toutes', label: 'Toutes', statuts: ['sauvegardee', 'envoyee', 'en_cours_examen', 'proposition'] },
  { id: 'sauvegardees', label: 'Sauvegardées', statuts: ['sauvegardee'] },
  { id: 'envoyees', label: 'Envoyées', statuts: ['envoyee'] },
  { id: 'en_cours_examen', label: 'En cours d’examen', statuts: ['en_cours_examen'] },
  { id: 'proposition', label: 'Proposition d’embauche', statuts: ['proposition'] },
  { id: 'archivees', label: 'Archivées', statuts: ['non_retenue', 'offre_close', 'retiree'] },
]

export const statutSuiviMeta: Record<
  Exclude<StatutSuivi, 'sauvegardee'>,
  { label: string, ton?: 'info' | 'success' | 'error' }
> = {
  envoyee: { label: 'Envoyée' },
  en_cours_examen: { label: 'En cours d’examen', ton: 'info' },
  proposition: { label: 'Proposition d’embauche', ton: 'success' },
  non_retenue: { label: 'Non retenue', ton: 'error' },
  offre_close: { label: 'Offre close' },
  retiree: { label: 'Retirée' },
}

export const opportunites: Opportunite[] = [
  {
    id: 'animation',
    intitule: 'Chef de projet animation',
    organisme: 'Université de Bordeaux',
    statut: 'sauvegardee',
    conversationsNonLues: 0,
    derniereActivite: d(12, 17),
  },
  {
    id: 'instructeur-gironde',
    intitule: 'Instructeur administratif',
    organisme: 'Préfecture de la Gironde',
    statut: 'en_cours_examen',
    conversationsNonLues: 1,
    derniereActivite: d(12, 16),
  },
  {
    id: 'instructeur-bordeaux',
    intitule: 'Instructeur administratif',
    organisme: 'Université de Bordeaux',
    statut: 'en_cours_examen',
    conversationsNonLues: 0,
    derniereActivite: d(12, 12),
  },
  {
    id: 'chef-projet-si',
    intitule: 'Chef de projet SI',
    organisme: 'Direction interministérielle du numérique',
    statut: 'en_cours_examen',
    conversationsNonLues: 1,
    derniereActivite: d(12, 9),
  },
  {
    id: 'rh',
    intitule: 'Responsable ressources humaines',
    organisme: 'Conseil départemental du Rhône',
    statut: 'envoyee',
    conversationsNonLues: 0,
    derniereActivite: d(12, 2),
  },
  {
    id: 'paie',
    intitule: 'Gestionnaire de paie',
    organisme: 'Centre hospitalier de Valence',
    statut: 'non_retenue',
    conversationsNonLues: 0,
    derniereActivite: d(11, 28),
  },
  {
    id: 'communication',
    intitule: 'Chargé de communication',
    organisme: 'Ville de Nantes',
    statut: 'offre_close',
    conversationsNonLues: 0,
    derniereActivite: d(11, 20),
  },
  {
    id: 'analyste',
    intitule: 'Analyste données',
    organisme: 'Insee',
    statut: 'retiree',
    conversationsNonLues: 0,
    derniereActivite: d(11, 5),
  },
]
