import type { Activity } from '../types'
import { screen } from '@testing-library/vue'
import { describe, expect, it } from 'vitest'
import { ACTIVITE, ORGANISME_UUID, RECRUTEMENT_UUID } from '@/test/fixtures/candidatures'
import { renderWithApp } from '@/test/render'
import ActivityList from './ActivityList.vue'

const REVOCATION: Activity = {
  ...ACTIVITE,
  utilisateur_id: null,
  utilisateur_prenom: '',
  utilisateur_nom: '',
  actor_type: 'systeme',
  event_name: 'AgentRecrutementRevoque',
  object_type: 'recrutement',
  object_id: RECRUTEMENT_UUID,
  membre_prenom: 'Abbu',
  membre_nom: 'Daï',
}

function renderList(activities: Activity[]) {
  return renderWithApp(ActivityList, {
    props: {
      activities,
      context: 'organisme',
      scope: { organismeUuid: ORGANISME_UUID },
      motifLabels: new Map(),
      pending: false,
      error: null,
      skeletonCount: 1,
      emptyTitle: 'Aucune activité',
    },
  })
}

describe('activityList', () => {
  it('names the system as the author of its activities', async () => {
    await renderList([REVOCATION])

    expect(screen.getByRole('listitem')).toHaveTextContent('Système a retiré Abbu Daï de l\'équipe')
  })

  it('shows only the activities of the new page when two of them share a type and a date', async () => {
    const first = { ...REVOCATION, membre_prenom: 'Alice' }
    const second = { ...REVOCATION, object_id: 'aaaaaaaa-0001-0001-0001-000000000002', membre_prenom: 'Bilal' }
    const older = { ...REVOCATION, occurred_at: '2026-09-28T10:00:00', membre_prenom: 'Chloé' }
    const oldest = { ...REVOCATION, occurred_at: '2026-09-27T10:00:00', membre_prenom: 'David' }
    const { rerender } = await renderList([first, older, second])

    await rerender({ activities: [older, second, first, oldest] })

    const names = screen.getAllByRole('listitem').map(item => item.textContent?.match(/Alice|Bilal|Chloé|David/)?.[0])
    expect(names).toEqual(['Chloé', 'Bilal', 'Alice', 'David'])
  })
})
