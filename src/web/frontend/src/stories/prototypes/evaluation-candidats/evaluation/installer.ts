// Branche l'évaluation des candidats dans les vrais écrans, dans le routeur du proto seulement (le code de l'application
// n'est pas modifié) :
// - un 3e affichage « Grille » à côté de Kanban et Liste (variante A1), avec son propre panneau de candidature ;
// - un onglet « Évaluation » dans le panneau d'une candidature, quel que soit l'affichage.
// Les libellés et noms de routes partagés sont complétés le temps que le proto est affiché, puis remis comme avant.

import type { RouteRecordRaw } from 'vue-router'
// eslint-disable-next-line no-restricted-imports -- proto : ajoute un onglet au panneau d'une candidature, voir plus haut
import { CANDIDATURE_PANEL_TAB_ICONS, CANDIDATURE_PANEL_TAB_LABELS } from '@/features/candidatures/constants/candidature'
import { CANDIDATURE_PANEL_ROUTE_NAMES, CANDIDATURES_LAYOUT_ROUTE_NAMES } from '@/router/names'

export const GRILLE_ROUTE = 'proto-candidatures-grille'
const PREFIXE_GRILLE = 'proto-grille-candidature'
const PREFIXE_LISTE = 'recrutement-liste-candidature'

type Noms = Record<string, Record<string, string>>

function nomEvaluation(tabs: Record<string, string>): string {
  return `${tabs.candidature}-evaluation`
}

/** Route de l'onglet « Évaluation », à ajouter aux onglets d'un panneau de candidature. */
function routeEvaluation(tabs: Record<string, string>, props: RouteRecordRaw['props']): RouteRecordRaw {
  return {
    path: 'evaluation',
    name: nomEvaluation(tabs),
    component: () => import('./FicheEvaluation.vue'),
    props,
    meta: { tab: 'evaluation' },
  }
}

function renommer(route: RouteRecordRaw): RouteRecordRaw {
  const copie = { ...route } as RouteRecordRaw & { children?: RouteRecordRaw[] }
  if (typeof copie.name === 'string') {
    copie.name = copie.name.replace(PREFIXE_LISTE, PREFIXE_GRILLE)
  }
  if (copie.children) {
    copie.children = copie.children.map(renommer)
  }
  return copie
}

/** Panneau d'une candidature (route `candidatures/:candidatureUuid`) avec l'onglet « Évaluation » en plus. */
function avecOngletEvaluation(panneau: RouteRecordRaw): RouteRecordRaw {
  const onglets = panneau.children ?? []
  const cv = onglets.find(r => r.path === '')
  if (!cv || typeof cv.name !== 'string') {
    return panneau
  }
  const tabs = { candidature: cv.name }
  return { ...panneau, children: [onglets[0]!, routeEvaluation(tabs, cv.props), ...onglets.slice(1)] } as RouteRecordRaw
}

/**
 * Copie des routes de l'application avec : l'onglet Candidatures du recrutement remplacé par celui du proto (sélecteur
 * à trois affichages), l'affichage « Grille », et l'onglet « Évaluation » dans chaque panneau de candidature.
 */
export function routesAvecEvaluation(routes: RouteRecordRaw[]): RouteRecordRaw[] {
  return routes.map(function copier(route): RouteRecordRaw {
    const nom = route.name
    let copie = { ...route } as RouteRecordRaw & { children?: RouteRecordRaw[] }

    if (nom === CANDIDATURES_LAYOUT_ROUTE_NAMES.kanban || nom === CANDIDATURES_LAYOUT_ROUTE_NAMES.liste) {
      return { ...copie, children: (copie.children ?? []).map(avecOngletEvaluation) } as RouteRecordRaw
    }

    // Le parent des affichages : on remplace sa vue et on ajoute la grille, copiée de la liste.
    const liste = copie.children?.find(r => r.name === CANDIDATURES_LAYOUT_ROUTE_NAMES.liste)
    if (liste) {
      const grille = renommer({
        ...liste,
        path: 'grille',
        name: GRILLE_ROUTE,
        component: () => import('../variants/grille/GrilleSynthese.vue'),
        meta: { candidaturesLayout: 'grille' },
      } as unknown as RouteRecordRaw)
      copie = {
        ...copie,
        component: () => import('./CandidaturesTabProto.vue'),
        children: [...copie.children!.map(copier), { ...grille, children: (grille.children ?? []).map(avecOngletEvaluation) } as RouteRecordRaw],
      } as typeof copie
      return copie
    }

    if (copie.children) {
      copie.children = copie.children.map(copier)
    }
    return copie
  })
}

function nomsPanneau(prefixe: string) {
  const tabs: Record<string, string> = {
    candidature: prefixe,
    evaluation: `${prefixe}-evaluation`,
    historique: `${prefixe}-historique`,
    documents: `${prefixe}-documents`,
    notes: `${prefixe}-notes`,
    messages: `${prefixe}-messages`,
  }
  return {
    tabs,
    conversations: { conversations: tabs.messages!, create: `${prefixe}-nouvelle-conversation`, conversation: `${prefixe}-conversation` },
    notes: { notes: tabs.notes!, create: `${prefixe}-nouvelle-note` },
  }
}

/** Complète libellés, icônes et noms de routes partagés ; renvoie de quoi les remettre comme avant. */
export function installerEvaluation(): () => void {
  const libelles = CANDIDATURE_PANEL_TAB_LABELS as Record<string, string>
  const icones = CANDIDATURE_PANEL_TAB_ICONS as Record<string, string>
  const affichages = CANDIDATURES_LAYOUT_ROUTE_NAMES as Record<string, string>
  const panneaux = CANDIDATURE_PANEL_ROUTE_NAMES as unknown as Record<string, Noms[string] & { tabs: Record<string, string> }>

  const avantLibelles = { ...libelles }
  const avantIcones = { ...icones }

  // « Évaluation » en 2e position, juste après « Candidature ».
  function inserer(cible: Record<string, string>, valeur: string) {
    const reste = Object.entries(cible).filter(([k]) => k !== 'candidature')
    for (const k of Object.keys(cible)) {
      delete cible[k]
    }
    cible.candidature = (cible === libelles ? avantLibelles : avantIcones).candidature!
    cible.evaluation = valeur
    for (const [k, v] of reste) {
      cible[k] = v
    }
  }
  inserer(libelles, 'Évaluation')
  inserer(icones, 'ri:scales-3-line')

  for (const layout of ['kanban', 'liste']) {
    const tabs = panneaux[layout]!.tabs
    tabs.evaluation = nomEvaluation(tabs)
  }
  affichages.grille = GRILLE_ROUTE
  panneaux.grille = nomsPanneau(PREFIXE_GRILLE) as unknown as (typeof panneaux)[string]

  return () => {
    for (const [cible, avant] of [[libelles, avantLibelles], [icones, avantIcones]] as const) {
      for (const k of Object.keys(cible)) {
        delete cible[k]
      }
      Object.assign(cible, avant)
    }
    for (const layout of ['kanban', 'liste']) {
      delete panneaux[layout]!.tabs.evaluation
    }
    delete affichages.grille
    delete panneaux.grille
  }
}
