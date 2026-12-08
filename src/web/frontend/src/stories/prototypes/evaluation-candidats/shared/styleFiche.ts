// Présentation de l'onglet « Évaluation » (Alice, 08/12/2026), choisie par la story :
// - sections : titres et traits de séparation (version par défaut) ;
// - accordeon : sections repliables, d'après l'accordéon du DSFR.
import { ref } from 'vue'

export type StyleFiche = 'sections' | 'accordeon'

export const styleFiche = ref<StyleFiche>('sections')
