/* eslint-disable no-restricted-imports -- proto : reprend les briques de l'écran des candidatures de l'application */
// Cellules de la grille de synthèse (variante A1). Chaque ligne porte la candidature, son évaluation et son rang.

import type { CritereId, Evaluation } from '../../data/evaluations'
import type { CandidatureListe } from '@/features/candidatures/types'
import { defineComponent, h } from 'vue'
import { RouterLink } from 'vue-router'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { formatCandidatName } from '@/features/candidatures/format'
import { CANDIDATURE_PANEL_ROUTE_NAMES } from '@/router/names'
import { nbNotes } from '../../data/evaluations'
import AvisRapide from '../../shared/AvisRapide.vue'
import NoteCritere from '../../shared/NoteCritere.vue'
import TotalNote from '../../shared/TotalNote.vue'

export interface LigneGrille extends CandidatureListe {
  evaluation: Evaluation
  total: number | null
  rang: number | null
  /** Rang proposé avant envoi (ajustable à la main), pour le tri. */
  rangPropose?: number | null
}

const panneauGrille = () => (CANDIDATURE_PANEL_ROUTE_NAMES as unknown as Record<string, { tabs: Record<string, string> }>).grille!.tabs

export const CandidatCell = defineComponent({
  props: { row: { type: Object as () => LigneGrille, required: true } },
  setup: props => () => h(RouterLink, {
    'to': { name: panneauGrille().evaluation, params: { candidatureUuid: props.row.uuid } },
    'class': 'grille-candidat',
    'data-candidature-uuid': props.row.uuid,
  }, () => formatCandidatName(props.row.candidat)),
})

export function noteCell(critere: CritereId, legende: () => string, verrouille: () => boolean) {
  return defineComponent({
    props: { row: { type: Object as () => LigneGrille, required: true } },
    setup: props => () => h(NoteCritere, {
      'modelValue': props.row.evaluation.notes[critere],
      'onUpdate:modelValue': (v: Evaluation['notes'][CritereId]) => {
        props.row.evaluation.notes[critere] = v
      },
      'legende': `${legende()} — ${formatCandidatName(props.row.candidat)}`,
      'compact': true,
      'disabled': verrouille(),
    }),
  })
}

/** Rang final du classement validé ; flèche et motif quand le candidat a été remonté au-dessus de son rang des notes. */
export function rangFinalCell(motifDe: (uuid: string) => string | undefined, rangDe: (uuid: string) => number | null) {
  return defineComponent({
    props: { row: { type: Object as () => LigneGrille, required: true } },
    setup: props => () => {
      const rang = rangDe(props.row.uuid)
      if (rang === null) {
        return h('span', { class: 'grille-vide' }, '—')
      }
      const motif = motifDe(props.row.uuid)
      return h('span', { class: 'grille-rang-final', title: motif ? `Remonté : ${motif}` : undefined }, [
        h('strong', String(rang)),
        motif ? h(CspIcon, { 'name': 'ri:arrow-up-line', 'size': 14, 'aria-hidden': 'true' }) : null,
        motif ? h('span', { class: 'sr-only' }, `, remonté : ${motif}`) : null,
      ])
    },
  })
}

export const TotalCell = defineComponent({
  props: { row: { type: Object as () => LigneGrille, required: true } },
  setup: props => () => h(TotalNote, { total: props.row.total, notes: nbNotes(props.row.evaluation) }),
})

export const PrioriteCell = defineComponent({
  props: { row: { type: Object as () => LigneGrille, required: true } },
  setup: props => () => {
    const p = props.row.evaluation.prioritesMutation
    return p.length
      ? h('span', { title: p.join('\n') }, h(CspBadge, { label: p.length > 1 ? `Oui (${p.length})` : 'Oui', type: 'warning', size: 'sm' }))
      : h('span', { class: 'grille-vide' }, 'Non')
  },
})

const AVIS = { favorable: 'Favorable', non_favorable: 'Défavorable' } as const
// Autres outils (tests, références, CREP) : d'autres mots que l'avis du manager, et sans couleur, pour ne pas les
// confondre avec la colonne « Avis » (Alice, 08/12/2026).
const OUTILS = { favorable: 'Concluant', non_favorable: 'Non concluant' } as const

export function avisCell(cle: 'outils' | 'conclusion') {
  return defineComponent({
    props: { row: { type: Object as () => LigneGrille, required: true } },
    setup: props => () => {
      const v = props.row.evaluation[cle]
      if (v && cle === 'outils') {
        return h('span', OUTILS[v])
      }
      return v
        ? h(CspBadge, { label: AVIS[v], type: v === 'favorable' ? 'success' : 'error', variant: 'soft', size: 'sm' })
        : h('span', { class: 'grille-vide' }, '—')
    },
  })
}

/** Avis général en un clic (Alice, 09/12/2026) : favorable ou défavorable (argumenté), comme les notes. */
export function conclusionCell(verrouille: () => boolean) {
  return defineComponent({
    props: { row: { type: Object as () => LigneGrille, required: true } },
    setup: props => () => h(AvisRapide, {
      'modelValue': props.row.evaluation.conclusion,
      'onUpdate:modelValue': (v: Evaluation['conclusion']) => {
        props.row.evaluation.conclusion = v
      },
      'argumentaire': props.row.evaluation.argumentaire,
      'onUpdate:argumentaire': (v: string) => {
        props.row.evaluation.argumentaire = v
      },
      'legende': `Avis général — ${formatCandidatName(props.row.candidat)}`,
      'candidat': formatCandidatName(props.row.candidat),
      'disabled': verrouille(),
    }),
  })
}

/**
 * Rang proposé, ajustable à la main avant envoi (Alice, 09/12/2026) : flèches pour monter ou descendre d'une place ;
 * flèche bleue quand le candidat est au-dessus de son rang des notes (un motif sera demandé à l'envoi).
 */
export function rangProposeCell(
  rangDe: (uuid: string) => number | null,
  nombre: () => number,
  deplacer: (uuid: string, delta: -1 | 1) => void,
  verrouille: () => boolean,
) {
  return defineComponent({
    props: { row: { type: Object as () => LigneGrille, required: true } },
    setup: props => () => {
      const rang = rangDe(props.row.uuid)
      if (rang === null) {
        return h('span', { class: 'grille-vide' }, '—')
      }
      const nom = formatCandidatName(props.row.candidat)
      const remonte = props.row.rang !== null && rang < props.row.rang
      const fleche = (delta: -1 | 1) => h('button', {
        'type': 'button',
        'class': 'grille-rang__fleche',
        'disabled': verrouille() || (delta < 0 ? rang === 1 : rang === nombre()),
        'aria-label': `${delta < 0 ? 'Monter' : 'Descendre'} ${nom} d'une place`,
        'title': delta < 0 ? 'Monter d\'une place' : 'Descendre d\'une place',
        'onClick': () => deplacer(props.row.uuid, delta),
      }, h(CspIcon, { 'name': delta < 0 ? 'ri:arrow-up-s-line' : 'ri:arrow-down-s-line', 'size': 16, 'aria-hidden': 'true' }))
      return h('span', { class: 'grille-rang' }, [
        h('span', { class: 'grille-rang-final', title: remonte ? 'Au-dessus du rang des notes : motif demandé à l\'envoi' : undefined }, [
          h('strong', String(rang)),
          remonte ? h(CspIcon, { 'name': 'ri:arrow-up-line', 'size': 14, 'aria-hidden': 'true', 'class': 'grille-rang__remonte' }) : null,
          remonte ? h('span', { class: 'sr-only' }, ', au-dessus du rang des notes') : null,
        ]),
        verrouille() ? null : h('span', { class: 'grille-rang__fleches' }, [fleche(-1), fleche(1)]),
      ])
    },
  })
}
