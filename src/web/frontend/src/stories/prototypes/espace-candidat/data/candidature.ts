import type { ReponsesQualification } from '../shared/QuestionsQualification.vue'

// Données de la candidature depuis l'offre (CandidatureOffre.vue, Alice 21/12/2026).
export interface Coordonnees {
  nom: string
  prenom: string
  email: string
  telephone: string
  localisation: string
}

export interface DonneesCandidature {
  coordonnees: Coordonnees
  cv: string | null
  lettre: string | null
  reponses: ReponsesQualification
}

export const QUESTIONS = [
  { cle: 'titulaireFp', label: 'Êtes-vous titulaire de la fonction publique ?' },
  { cle: 'disponibleSeptembre', label: 'Êtes-vous disponible à partir de septembre ?' },
  { cle: 'permisB', label: 'Possédez-vous le permis B ?' },
] as const
