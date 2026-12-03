// « Paramètres du recrutement » (Alice, 03/12/2026) : une page à deux onglets, sur le modèle des « Paramètres de
// l'organisme », qui reprend les écrans existants « Étapes » et « Équipe » du recrutement. Les routes des étapes
// et de l'équipe de l'application sont remplacées, dans le routeur du proto seulement, par les onglets de cette page :
// tout ce qui y menait arrive ici. L'onglet « Équipe » de la page du recrutement est retiré (Alice, 03/12/2026).
import type { Router, RouteRecordNameGeneric } from 'vue-router'
import type { PointPreparation } from '../variants/mvp/pont'
// eslint-disable-next-line no-restricted-imports -- proto : retire un onglet de la page du recrutement, voir plus haut
import { RECRUTEMENT_DETAIL_TAB_LABELS } from '@/features/recrutements/constants/recrutement'
import { RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES, RECRUTEMENT_ETAPES_ROUTE_NAME } from '@/router/names'

export const PARAMETRES_RECRUTEMENT_ROUTES = {
  etapes: RECRUTEMENT_ETAPES_ROUTE_NAME,
  equipe: RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES.equipe,
} as const

export function installerParametresRecrutement(router: Router) {
  router.removeRoute(PARAMETRES_RECRUTEMENT_ROUTES.etapes)
  router.removeRoute(PARAMETRES_RECRUTEMENT_ROUTES.equipe)
  router.addRoute({
    path: '/organismes/:organismeUuid/recrutements/:recrutementUuid/parametres',
    component: () => import('./ParametresRecrutement.vue'),
    props: true,
    children: [
      {
        path: 'etapes',
        name: PARAMETRES_RECRUTEMENT_ROUTES.etapes,
        component: () => import('./ParametresRecrutementEtapes.vue'),
        props: true,
        meta: { tab: 'etapes' },
      },
      {
        path: 'equipe',
        name: PARAMETRES_RECRUTEMENT_ROUTES.equipe,
        component: () => import('@/features/equipe-recrutement/views/EquipeRecrutementView.vue'),
        props: true,
        meta: { tab: 'equipe' },
      },
    ],
  })
}

/** Retire l'onglet « Équipe de recrutement » de la page du recrutement, le temps que le proto est affiché. */
export function retirerOngletEquipe(): () => void {
  const onglets = RECRUTEMENT_DETAIL_TAB_LABELS as Record<string, string>
  const origine = onglets.equipe
  delete onglets.equipe
  return () => {
    if (origine !== undefined) {
      onglets.equipe = origine
    }
  }
}

/** Point de « Reste à préparer » (onglet Recrutement de l'offre) qui correspond à l'écran affiché. */
export function pointDeRoute(nom: RouteRecordNameGeneric | null | undefined): PointPreparation | undefined {
  if (nom === PARAMETRES_RECRUTEMENT_ROUTES.etapes) {
    return 'etapes'
  }
  return nom === PARAMETRES_RECRUTEMENT_ROUTES.equipe ? 'equipe' : undefined
}
