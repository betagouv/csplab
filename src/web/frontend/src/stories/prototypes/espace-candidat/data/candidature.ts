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

// 7 questions, le maximum possible aujourd'hui (retour de Marion, 30/12/2026).
export const QUESTIONS = [
  { cle: 'titulaireFp', label: 'Êtes-vous titulaire de la fonction publique ?' },
  { cle: 'disponibleSeptembre', label: 'Êtes-vous disponible à partir de septembre ?' },
  { cle: 'permisB', label: 'Possédez-vous le permis B ?' },
  { cle: 'deplacements', label: 'Acceptez-vous des déplacements ponctuels en région ?' },
  { cle: 'administrationCentrale', label: 'Avez-vous déjà travaillé en administration centrale ?' },
  { cle: 'anglais', label: 'Maîtrisez-vous l’anglais à l’écrit ?' },
  { cle: 'teletravail', label: 'Souhaitez-vous télétravailler une partie de la semaine ?' },
] as const
