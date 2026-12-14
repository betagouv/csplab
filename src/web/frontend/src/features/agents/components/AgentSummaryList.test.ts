import type { AgentSummary } from '../types'
import { render, screen, within } from '@testing-library/vue'
import { describe, expect, it } from 'vitest'
import { setupUser } from '@/test/render'
import AgentSummaryList from './AgentSummaryList.vue'

const COMPTE: AgentSummary = {
  uuid: 'aaaaaaaa-0001-0001-0001-000000000001',
  prenom: 'Jeanne',
  nom: 'Dupont',
  email: 'jeanne.dupont@example.gouv.fr',
  pending: false,
}

const INVITATION: AgentSummary = {
  uuid: 'aaaaaaaa-0002-0002-0002-000000000002',
  prenom: '',
  nom: '',
  email: 'paul.bernard@example.gouv.fr',
  pending: true,
}

const SECONDE_INVITATION: AgentSummary = {
  ...INVITATION,
  uuid: 'aaaaaaaa-0003-0003-0003-000000000003',
  email: 'lea.martin@example.gouv.fr',
}

function renderList(agents: AgentSummary[]) {
  return render(AgentSummaryList, {
    props: { agents, subject: 'Commune de Gap' },
    slots: { empty: 'Aucun superviseur' },
  })
}

describe('agentSummaryList', () => {
  it('names the accounts and counts the invitations apart, without their email', () => {
    renderList([COMPTE, INVITATION])

    expect(screen.getByText('Jeanne Dupont')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: '+1 invitation en attente pour Commune de Gap' })).toBeInTheDocument()
    expect(screen.queryByText(INVITATION.email)).not.toBeInTheDocument()
    expect(screen.queryByText('Aucun superviseur')).not.toBeInTheDocument()
  })

  it('lists the invited emails when the invitations are opened', async () => {
    const user = setupUser()
    renderList([COMPTE, INVITATION, SECONDE_INVITATION])

    await user.click(screen.getByRole('button', { name: '+2 invitations en attente pour Commune de Gap' }))

    const invitations = await screen.findByRole('list', { name: 'Invitations en attente' })
    expect(within(invitations).getAllByRole('listitem').map(item => item.textContent?.trim())).toEqual([
      INVITATION.email,
      SECONDE_INVITATION.email,
    ])
  })

  it('shows the empty content when no account is there yet, next to the invitations', () => {
    renderList([INVITATION])

    expect(screen.getByText('Aucun superviseur')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: '+1 invitation en attente pour Commune de Gap' })).toBeInTheDocument()
  })
})
