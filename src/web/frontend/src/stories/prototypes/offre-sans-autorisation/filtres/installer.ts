// Remplace l'onglet « Candidatures » dans le routeur du proto seulement ; le code de l'application n'est pas modifié.
import type { RouteRecordRaw } from 'vue-router'
import { CANDIDATURES_LAYOUT_ROUTE_NAMES } from '@/router/names'

export function routesAvecFiltres(routes: RouteRecordRaw[]): RouteRecordRaw[] {
  return routes.map((route) => {
    if (!route.children) {
      return route
    }
    const onglet = route.children.some(r => r.name === CANDIDATURES_LAYOUT_ROUTE_NAMES.kanban)
    return {
      ...route,
      ...(onglet ? { component: () => import('./OngletCandidatures.vue') } : {}),
      children: routesAvecFiltres(route.children),
    } as RouteRecordRaw
  })
}
