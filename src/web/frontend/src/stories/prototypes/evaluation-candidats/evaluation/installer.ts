// Branche l'évaluation des candidats dans les vrais écrans, dans le routeur du proto seulement (le code de l'application
// n'est pas modifié) :
// - un 3e affichage « Grille » à côté de Kanban et Liste (variante A1), avec son propre panneau de candidature ;
// - un onglet « Évaluation » dans le panneau d'une candidature, quel que soit l'affichage.
// Les libellés et noms de routes partagés sont complétés le temps que le proto est affiché, puis remis comme avant.

import type { RouteLocationNormalized, RouteRecordRaw } from 'vue-router'
// eslint-disable-next-line no-restricted-imports -- proto : ajoute un onglet au panneau d'une candidature, voir plus haut
import { CANDIDATURE_PANEL_TAB_ICONS, CANDIDATURE_PANEL_TAB_LABELS } from '@/features/candidatures/constants/candidature'
// eslint-disable-next-line no-restricted-imports -- proto : ajoute un onglet à la page du recrutement (A1 bis)
import { RECRUTEMENT_DETAIL_TAB_ICONS, RECRUTEMENT_DETAIL_TAB_LABELS } from '@/features/recrutements/constants/recrutement'
import { CANDIDATURE_PANEL_ROUTE_NAMES, CANDIDATURES_LAYOUT_ROUTE_NAMES, RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES } from '@/router/names'

/**
 * Où vit la grille : `affichage` = 3e affichage à côté de Kanban et Liste (A1) ; `onglet` = onglet « Grille de
 * sélection » de la page du recrutement, à côté de Candidatures (A1 bis, Alice, 08/12/2026).
 */
export type PlaceGrille = 'affichage' | 'onglet'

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
export function routesAvecEvaluation(routes: RouteRecordRaw[], place: PlaceGrille = 'affichage'): RouteRecordRaw[] {
  const listeDe = (r: RouteRecordRaw) => r.children?.find(c => c.name === CANDIDATURES_LAYOUT_ROUTE_NAMES.liste)

  function grilleDepuis(liste: RouteRecordRaw, path: string): RouteRecordRaw {
    const grille = renommer({
      ...liste,
      path,
      name: GRILLE_ROUTE,
      component: () => import('../variants/grille/GrilleSynthese.vue'),
      meta: { candidaturesLayout: 'grille' },
    } as unknown as RouteRecordRaw)
    return { ...grille, children: (grille.children ?? []).map(avecOngletEvaluation) } as RouteRecordRaw
  }

  return routes.map(function copier(route): RouteRecordRaw {
    const nom = route.name
    let copie = { ...route } as RouteRecordRaw & { children?: RouteRecordRaw[] }

    if (nom === CANDIDATURES_LAYOUT_ROUTE_NAMES.kanban || nom === CANDIDATURES_LAYOUT_ROUTE_NAMES.liste) {
      return { ...copie, children: (copie.children ?? []).map(avecOngletEvaluation) } as RouteRecordRaw
    }

    // A1 bis — la page du recrutement (parent de l'onglet Candidatures) : on ajoute l'onglet « Grille de sélection ».
    const candidatures = copie.children?.find(c => listeDe(c))
    if (place === 'onglet' && candidatures) {
      const selection = {
        path: 'selection',
        component: () => import('./CandidaturesTabProto.vue'),
        props: (r: RouteLocationNormalized) => ({ organismeUuid: String(r.params.organismeUuid), recrutementUuid: String(r.params.recrutementUuid), affichages: false }),
        meta: { tab: 'selection' },
        children: [grilleDepuis(listeDe(candidatures)!, '')],
      } as RouteRecordRaw
      const enfants = copie.children!.map(copier)
      enfants.splice(enfants.indexOf(enfants.find(c => c.path === candidatures.path)!) + 1, 0, selection)
      return { ...copie, component: () => import('./RecrutementViewProto.vue'), children: enfants } as RouteRecordRaw
    }

    // A1 — le parent des affichages : on remplace sa vue et on ajoute la grille, copiée de la liste.
    const liste = listeDe(copie)
    if (place === 'affichage' && liste) {
      copie = {
        ...copie,
        component: () => import('./CandidaturesTabProto.vue'),
        children: [...copie.children!.map(copier), grilleDepuis(liste, 'grille')],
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
export function installerEvaluation(place: PlaceGrille = 'affichage'): () => void {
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

  // A1 bis : onglet « Grille de sélection » juste après « Candidatures ». Au retrait, on enlève seulement cette clé :
  // les autres onglets (déjà adaptés par `adapterOnglets`) gardent leur ordre.
  const ongletsRecrutement = [RECRUTEMENT_DETAIL_TAB_LABELS, RECRUTEMENT_DETAIL_TAB_ICONS, RECRUTEMENT_DETAIL_TAB_ROUTE_NAMES] as unknown as Record<string, string>[]
  if (place === 'onglet') {
    const valeurs = ['Grille de sélection', 'ri:grid-line', GRILLE_ROUTE]
    ongletsRecrutement.forEach((cible, i) => {
      const reste = Object.entries(cible).filter(([k]) => k !== 'candidatures')
      const premier = cible.candidatures!
      for (const k of Object.keys(cible)) {
        delete cible[k]
      }
      Object.assign(cible, { candidatures: premier, selection: valeurs[i] }, Object.fromEntries(reste))
    })
  }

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
    for (const cible of ongletsRecrutement) {
      delete cible.selection
    }
  }
}
