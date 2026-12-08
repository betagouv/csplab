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
import NoteCritere from '../../shared/NoteCritere.vue'
import TotalNote from '../../shared/TotalNote.vue'

export interface LigneGrille extends CandidatureListe {
  evaluation: Evaluation
  total: number | null
  rang: number | null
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

const AVIS = { favorable: 'Favorable', non_favorable: 'Non favorable' } as const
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

function dateCourte(iso: string): string {
  return new Date(`${iso}T12:00:00`).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' })
}

/** Suites de la présélection : entretien prévu, non retenue (refus sans entretien), ou rien encore. */
export function preselection(l: LigneGrille): string {
  if (l.evaluation.dateEntretien) {
    return `Entretien le ${dateCourte(l.evaluation.dateEntretien)}`
  }
  return l.etape.categorie === 'REFUS' ? 'Non retenue' : '—'
}

/** Suites de l'entretien : déduites de l'étape (Recrutement = retenue, Refus après entretien = non retenue). */
export function suiteEntretien(l: LigneGrille): string {
  if (!l.evaluation.dateEntretien) {
    return '—'
  }
  if (l.etape.categorie === 'ACCEPTE') {
    return 'Retenue'
  }
  if (l.etape.categorie === 'REFUS') {
    return 'Non retenue'
  }
  return new Date(`${l.evaluation.dateEntretien}T23:59:00`) < new Date() ? 'À décider' : 'À venir'
}

export function statut(l: LigneGrille): string {
  const p = l.evaluation.profil
  return p.statut === 'titulaire' ? `Titulaire · ${p.categorie} · ${p.corps}` : `Contractuel · ${p.categorie}`
}
