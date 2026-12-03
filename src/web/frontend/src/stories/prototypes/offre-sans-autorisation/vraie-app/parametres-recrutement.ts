// « Paramètres du recrutement » (Alice, 03/12/2026) : une page à deux onglets, sur le modèle des « Paramètres de
// l'organisme », qui reprend les écrans existants « Étapes » et « Équipe » du recrutement. La route des étapes de
// l'application est remplacée, dans le routeur du proto seulement, par l'onglet de cette page : tout ce qui menait aux
// étapes y arrive. L'onglet « Équipe » de la page du recrutement reste en place.
import type { Router, RouteRecordNameGeneric } from 'vue-router'
import type { PointPreparation } from '../variants/mvp/pont'
import { RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES, RECRUTEMENT_ETAPES_ROUTE_NAME } from '@/router/names'

export const PARAMETRES_RECRUTEMENT_ROUTES = {
  etapes: RECRUTEMENT_ETAPES_ROUTE_NAME,
  equipe: 'proto-recrutement-parametres-equipe',
} as const

export function installerParametresRecrutement(router: Router) {
  router.removeRoute(RECRUTEMENT_ETAPES_ROUTE_NAME)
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

/** Point de « Préparer le recrutement » qui correspond à l'écran affiché. */
export function pointDeRoute(nom: RouteRecordNameGeneric | null | undefined): PointPreparation | undefined {
  if (nom === PARAMETRES_RECRUTEMENT_ROUTES.etapes) {
    return 'etapes'
  }
  return nom === PARAMETRES_RECRUTEMENT_ROUTES.equipe || nom === RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES.equipe ? 'equipe' : undefined
}
