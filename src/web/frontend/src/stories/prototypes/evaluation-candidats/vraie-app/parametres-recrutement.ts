// « Paramètres du recrutement » (Alice, 03/12/2026) : une page à deux onglets, sur le modèle des « Paramètres de
// l'organisme », qui reprend les écrans existants « Étapes » et « Équipe » du recrutement. Les routes des étapes
// et de l'équipe de l'application sont remplacées, dans le routeur du proto seulement, par les onglets de cette page :
// tout ce qui y menait arrive ici. L'onglet « Équipe » de la page du recrutement est retiré (Alice, 03/12/2026).
import type { Router, RouteRecordNameGeneric } from 'vue-router'
// eslint-disable-next-line no-restricted-imports -- proto : retire un onglet de la page du recrutement, voir plus haut
import { RECRUTEMENT_DETAIL_TAB_ICONS, RECRUTEMENT_DETAIL_TAB_LABELS } from '@/features/recrutements/constants/recrutement'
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

/**
 * Onglets de la page du recrutement, le temps que le proto est affiché : « Équipe de recrutement » retiré, « Activités et
 * tâches » renommé « Historique d'activité », avec l'icône des autres historiques (Alice, 03/12/2026).
 */
export function adapterOnglets(): () => void {
  const onglets = RECRUTEMENT_DETAIL_TAB_LABELS as Record<string, string>
  const icones = RECRUTEMENT_DETAIL_TAB_ICONS as Record<string, string>
  const origine = onglets.equipe
  const activite = { label: onglets['activites-et-taches'], icone: icones['activites-et-taches'] }
  delete onglets.equipe
  onglets['activites-et-taches'] = 'Historique d\'activité'
  icones['activites-et-taches'] = 'ri:history-line'
  return () => {
    if (origine !== undefined) {
      onglets.equipe = origine
    }
    if (activite.label && activite.icone) {
      onglets['activites-et-taches'] = activite.label
      icones['activites-et-taches'] = activite.icone
    }
  }
}

/** L'écran affiché est-il un onglet des Paramètres du recrutement ? */
export function dansParametresRecrutement(nom: RouteRecordNameGeneric | null | undefined): boolean {
  return nom === PARAMETRES_RECRUTEMENT_ROUTES.etapes || nom === PARAMETRES_RECRUTEMENT_ROUTES.equipe
}
