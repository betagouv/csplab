// Navigation du proto « Clôture d'un recrutement » : un petit routeur d'écrans, partagé par provide/inject.

import type { InjectionKey, Ref } from 'vue'
import { inject } from 'vue'

export type Ecran
  = | { nom: 'offres', filtre?: string }
    | { nom: 'creation', mode?: 'manuel' | 'duplication', offreId?: string }
    | { nom: 'rediger', id: string, etape?: number }
    | { nom: 'offre', id: string, section?: string }
    /** Pas un écran : publie l'offre, puis ouvre sa page (`publication.ts`). */
    | { nom: 'publier', id: string }
    | { nom: 'recrutement', id: string, vue?: 'etapes' | 'equipe' | 'liste' }
    | { nom: 'recrutements', onglet?: 'en_cours' | 'clos' }
    | { nom: 'parametres' }

export interface Nav {
  ecran: Ref<Ecran>
  aller: (e: Ecran) => void
  notifier: (texte: string) => void
  flash: Ref<string | null>
}

export const NAV: InjectionKey<Nav> = Symbol('nav-cloture-recrutement')
/** Affichage des compétences à comparer (retour PO, 01/12/2026), choisi par la story. */
export const AFFICHAGE_COMPETENCES: InjectionKey<'colonnes' | 'tags'> = Symbol('affichage-competences')
/** Navigation des étapes allégée, à tester (Alice, 10/12/2026). */
export const NAV_ALLEGEE: InjectionKey<boolean> = Symbol('nav-allegee')

export function useNav(): Nav {
  return inject(NAV)!
}
