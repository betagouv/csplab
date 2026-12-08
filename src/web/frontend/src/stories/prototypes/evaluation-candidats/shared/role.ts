// Démo du circuit de validation (Alice, 08/12/2026) : voir la grille en tant que membre de l'équipe de recrutement
// (remplit la grille, envoie le classement) ou en tant que personne qui valide (lecture seule, valide ou demande un
// changement d'ordre). Choisi dans la grille et par les stories.
import { ref } from 'vue'

export type RoleGrille = 'equipe' | 'valideur'

export const roleGrille = ref<RoleGrille>('equipe')
