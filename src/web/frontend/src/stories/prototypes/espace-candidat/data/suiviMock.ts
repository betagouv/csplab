// Données du suivi repris des maquettes Figma « Espace candidat ». Les intitulés et les compteurs
// sont ceux des maquettes ; les cartes que les maquettes comptent sans les montrer (une envoyée,
// trois archivées) viennent de espaceMock.ts.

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
  },
  {
    id: 'instructeur-gironde',
    intitule: 'Instructeur administratif',
    organisme: 'Préfecture de la Gironde',
    statut: 'en_cours_examen',
    conversationsNonLues: 1,
  },
  {
    id: 'instructeur-bordeaux',
    intitule: 'Instructeur administratif',
    organisme: 'Université de Bordeaux',
    statut: 'en_cours_examen',
    conversationsNonLues: 0,
  },
  {
    id: 'chef-projet-si',
    intitule: 'Chef de projet SI',
    organisme: 'Direction interministérielle du numérique',
    statut: 'en_cours_examen',
    conversationsNonLues: 1,
  },
  {
    id: 'rh',
    intitule: 'Responsable ressources humaines',
    organisme: 'Conseil départemental du Rhône',
    statut: 'envoyee',
    conversationsNonLues: 0,
  },
  {
    id: 'paie',
    intitule: 'Gestionnaire de paie',
    organisme: 'Centre hospitalier de Valence',
    statut: 'non_retenue',
    conversationsNonLues: 0,
  },
  {
    id: 'communication',
    intitule: 'Chargé de communication',
    organisme: 'Ville de Nantes',
    statut: 'offre_close',
    conversationsNonLues: 0,
  },
  {
    id: 'analyste',
    intitule: 'Analyste données',
    organisme: 'Insee',
    statut: 'retiree',
    conversationsNonLues: 0,
  },
]
