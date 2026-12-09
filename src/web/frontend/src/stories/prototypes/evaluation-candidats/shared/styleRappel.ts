// Façon d'afficher le rappel du classement sur les cartes du kanban (Alice, 08/12/2026 : « trop de tags et de badges »,
// à faire cohabiter avec les étiquettes) ; choisie par la story.
// - pastilles : rang en pastille bleue, total coloré, badge « Non favorable » (1re version) ;
// - discret : une ligne de texte gris sur la ligne de la date, sans couleur ;
// - coin : le rang seul, en haut à droite de la carte ; le reste dans la fiche et la grille ;
// - coin-pouce : essai du 09/12/2026, le rang en haut à droite précédé du pouce de l'avis général.
import { ref } from 'vue'

export type StyleRappel = 'pastilles' | 'discret' | 'coin' | 'coin-pouce'

// Version retenue par Alice (08/12/2026) : le rang seul en haut à droite.
export const styleRappel = ref<StyleRappel>('coin')
