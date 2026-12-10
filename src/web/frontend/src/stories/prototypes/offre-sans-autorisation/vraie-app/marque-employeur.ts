// Onglet « Marque employeur » ajouté aux Paramètres de l'organisme (Alice, 10/12/2026), dans le routeur du proto
// seulement : la présentation de l'organisme, rédigée par le superviseur, est reprise dans les offres.
import type { Router } from 'vue-router'
// eslint-disable-next-line no-restricted-imports -- proto : ajoute un onglet à la page de l'organisme, voir plus haut
import { ORGANISME_TAB_ICONS, ORGANISME_TAB_LABELS } from '@/features/organismes/constants/organisme'
import { ORGANISME_NAV_ROUTE_NAMES, ORGANISME_TAB_ROUTE_NAMES } from '@/router/names'

const ROUTE = 'organisme-marque-employeur'

export function installerMarqueEmployeur(router: Router) {
  router.addRoute(ORGANISME_NAV_ROUTE_NAMES.parametres, {
    path: 'marque-employeur',
    component: () => import('@/features/organismes/views/OrganismeView.vue'),
    props: true,
    children: [{ path: '', name: ROUTE, component: () => import('./MarqueEmployeur.vue'), meta: { tab: 'marque' } }],
  })
}

/** Ajoute l'onglet le temps que le proto est affiché ; renvoie de quoi le retirer. */
export function ajouterOngletMarque(): () => void {
  const labels = ORGANISME_TAB_LABELS as Record<string, string>
  const icones = ORGANISME_TAB_ICONS as Record<string, string>
  const routes = ORGANISME_TAB_ROUTE_NAMES as Record<string, string>
  labels.marque = 'Marque employeur'
  icones.marque = 'ri:building-line'
  routes.marque = ROUTE
  return () => {
    delete labels.marque
    delete icones.marque
    delete routes.marque
  }
}
