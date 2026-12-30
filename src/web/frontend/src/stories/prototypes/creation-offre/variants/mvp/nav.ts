// Navigation du proto « Offres sans autorisation » : un petit routeur d'écrans, partagé par provide/inject.

import type { InjectionKey, Ref } from 'vue'
import { inject } from 'vue'

export type Ecran
  = | { nom: 'offres', filtre?: string }
    | { nom: 'creation', mode?: 'manuel' | 'duplication', offreId?: string }
    | { nom: 'rediger', id: string, etape?: number, demande?: boolean }
    | { nom: 'offre', id: string, section?: string }
    /** Pas un écran : publie l'offre, puis ouvre sa page (`publication.ts`). */
    | { nom: 'publier', id: string }
    | { nom: 'recrutement', id: string, vue?: 'etapes' | 'equipe' }
    | { nom: 'recrutements', onglet?: 'en_cours' | 'clos' }
    | { nom: 'parametres' }

export interface Nav {
  ecran: Ref<Ecran>
  aller: (e: Ecran) => void
  notifier: (texte: string) => void
  flash: Ref<string | null>
}

export type AuthorizationMark = 'mention' | 'icon' | 'badge' | 'lock-only' | 'none'
export type ApprovalPlacement = 'sidebar' | 'top'
// Page dédiée « Autorisations » retirée (Alice, 30/12/2026) : elle séparait les offres et les offres à valider dans le menu.
export type ValidatorEntry = 'tab' | 'filter'
export type ValidatorWorkspace = 'integrated' | 'linked'
export type SectionFraming = 'cards' | 'dividers'
export type SaveLabelsMode = 'autosave' | 'explicit-save'
export type StepperVariant = 'compact-numbered' | 'compact-stacked' | 'alice-2ter' | 'compact-unnumbered' | 'detailed'

export const NAV: InjectionKey<Nav> = Symbol('nav-offre-autorisation')
/** Affichage des compétences à comparer (retour PO, 01/12/2026), choisi par la story. */
export const AFFICHAGE_COMPETENCES: InjectionKey<'colonnes' | 'tags'> = Symbol('affichage-competences')
/** Navigation des étapes allégée, à tester (Alice, 10/12/2026). */
export const NAV_ALLEGEE: InjectionKey<boolean> = Symbol('nav-allegee')
export const AUTHORIZATION_MARK: InjectionKey<Ref<AuthorizationMark>> = Symbol('authorization-mark')
export const APPROVAL_PLACEMENT: InjectionKey<Ref<ApprovalPlacement>> = Symbol('approval-placement')
export const VALIDATOR_ENTRY: InjectionKey<Ref<ValidatorEntry>> = Symbol('validator-entry')
export const VALIDATOR_WORKSPACE: InjectionKey<Ref<ValidatorWorkspace>> = Symbol('validator-workspace')
export const WITH_AUTHORIZATION: InjectionKey<Ref<boolean>> = Symbol('with-authorization')
export const SECTION_FRAMING: InjectionKey<Ref<SectionFraming>> = Symbol('section-framing')
export const SAVE_LABELS: InjectionKey<Ref<SaveLabelsMode>> = Symbol('save-labels')
export const STEPPER_VARIANT: InjectionKey<Ref<StepperVariant>> = Symbol('stepper-variant')

export function useNav(): Nav {
  return inject(NAV)!
}
