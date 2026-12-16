// Filtres des candidatures d'un recrutement (ticket betagouv/csplab#2824) : étapes (déjà dans l'application), étiquettes,
// conversations non lues et date de candidature. Les mêmes en kanban et en liste ; ils se cumulent entre eux et avec
// la recherche. Dans un même filtre à cases, une candidature correspond dès qu'elle a l'un des choix cochés.

import type { InjectionKey } from 'vue'
import type { CspCheckboxGroupOption } from '@/components/base/CspCheckboxGroup/CspCheckboxGroup.vue'
import type { components } from '@/types/api'
import { computed, inject, provide } from 'vue'
import { useDraft } from '@/composables/storage/useDraft'
// eslint-disable-next-line no-restricted-imports -- proto : complète les filtres du vrai écran
import { provideCandidaturesFilters } from '@/features/candidatures/composables/useCandidaturesFilters'
import { aujourdhui, plusJours } from '../variants/mvp/store'

type RecrutementListe = components['schemas']['RecrutementListe']
type CandidatureListe = components['schemas']['CandidatureListe']
type Filtrable = Pick<CandidatureListe, 'tags' | 'unread_conversations' | 'date_soumission'>

export interface FiltresCandidatures extends Record<string, unknown> {
  etapes: string[]
  etiquettes: string[]
  /** « non_lues » ou rien. */
  conversations: string[]
  date: 'toutes' | '7' | '30' | 'periode'
  du: string
  au: string
}

const vides = (): FiltresCandidatures => ({ etapes: [], etiquettes: [], conversations: [], date: 'toutes', du: '', au: '' })

export const OPTIONS_DATE: { value: FiltresCandidatures['date'], label: string }[] = [
  { value: 'toutes', label: 'Toutes les dates' },
  { value: '7', label: '7 derniers jours' },
  { value: '30', label: '30 derniers jours' },
  { value: 'periode', label: 'Choisir une période' },
]

/** Date locale AAAA-MM-JJ d'une date avec heure. */
function jour(date: string): string {
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function dateActive(f: FiltresCandidatures): boolean {
  return f.date === 'periode' ? Boolean(f.du || f.au) : f.date !== 'toutes'
}

function correspond(c: Filtrable, f: FiltresCandidatures): boolean {
  if (f.etiquettes.length && !c.tags.some(t => f.etiquettes.includes(t.uuid))) {
    return false
  }
  if (f.conversations.length && !c.unread_conversations) {
    return false
  }
  if (dateActive(f)) {
    const j = jour(c.date_soumission)
    return f.date === 'periode' ? (!f.du || j >= f.du) && (!f.au || j <= f.au) : j > plusJours(aujourdhui(), -Number(f.date))
  }
  return true
}

/**
 * Complète les filtres de l'application : les vues Kanban et Liste, inchangées, passent par les deux fonctions remplacées ici.
 * La recherche reste celle de l'application.
 */
function creer(liste: () => RecrutementListe | undefined) {
  const { draft, applied, canReset, syncDraft, apply, reset } = useDraft(vides)
  const app = provideCandidaturesFilters(() => liste()?.etapes ?? [])
  const origine = { filterEtapes: app.filterEtapes, filterCandidatures: app.filterCandidatures, reset: app.reset }
  const dansEtape = (uuid: string) => !applied.etapes.length || applied.etapes.includes(uuid)

  // Kanban : les colonnes restent affichées, même vides (ticket).
  app.filterEtapes = etapes => origine.filterEtapes(etapes)
    .map(e => ({ ...e, candidatures: dansEtape(e.uuid) ? e.candidatures.filter(c => correspond(c, applied)) : [] }))
  app.filterCandidatures = lignes => origine.filterCandidatures(lignes)
    .filter(c => dansEtape(c.etape.uuid) && correspond(c, applied))

  const toutes = computed(() => liste()?.results ?? [])
  // Seulement les étiquettes présentes dans ce recrutement : aucun choix ne mène à une liste vide à lui seul.
  const etiquettes = computed<CspCheckboxGroupOption[]>(() =>
    [...new Map(toutes.value.flatMap(c => c.tags).map(t => [t.uuid, t.name]))]
      .map(([value, label]) => ({ value, label }))
      .sort((a, b) => a.label.localeCompare(b.label, 'fr')))
  const nombre = computed(() => [applied.etapes.length, applied.etiquettes.length, applied.conversations.length, dateActive(applied)].filter(Boolean).length)
  const aucunResultat = computed(() => toutes.value.length > 0 && app.filterCandidatures(toutes.value).length === 0)

  return {
    draft,
    canReset,
    syncDraft,
    apply,
    nombre,
    aucunResultat,
    etiquettes,
    etapes: app.etapeOptions,
    search: app.search,
    flushSearch: app.flushSearch,
    /** Remet tout à zéro, recherche comprise, comme dans l'application. */
    reset: () => {
      reset()
      origine.reset()
    },
  }
}

const CLE: InjectionKey<ReturnType<typeof creer>> = Symbol('filtres-candidatures')

export function fournirFiltres(liste: () => RecrutementListe | undefined) {
  const filtres = creer(liste)
  provide(CLE, filtres)
  return filtres
}

export function useFiltres() {
  return inject(CLE)!
}
