import { fireEvent, render, screen } from '@testing-library/vue'
import { describe, expect, it } from 'vitest'
import { AGENT_RECHERCHE } from '@/test/fixtures/agents'
import { setupUser } from '@/test/render'
import AttachAgentForm from './AttachAgentForm.vue'

function renderForm(props: Record<string, unknown> = {}) {
  return render(AttachAgentForm, { props: { status: 'idle', agent: null, ...props } })
}

function emailInput() {
  return screen.getByRole('searchbox', { name: /^Courriel/ })
}

describe('attachAgentForm', () => {
  it('explains which email to enter', () => {
    renderForm()

    expect(emailInput()).toHaveAccessibleName(/Saisissez le courriel complet du compte\./)
  })

  it('rejects an invalid email without emitting a search', async () => {
    const user = setupUser()
    const { emitted } = renderForm()

    await user.type(emailInput(), 'jeanne.dupont')
    await user.click(screen.getByRole('button', { name: 'Rechercher' }))

    expect(emitted().search).toBeUndefined()
    expect(screen.getByText('Renseignez un courriel valide.')).toBeInTheDocument()
  })

  it('emits the trimmed email on search', async () => {
    const user = setupUser()
    const { emitted } = renderForm()

    await user.type(emailInput(), '  jeanne.dupont@example.com  ')
    await user.click(screen.getByRole('button', { name: 'Rechercher' }))

    expect(emitted().search).toEqual([['jeanne.dupont@example.com']])
  })

  it('shows the matching agent without any editable identity field', async () => {
    renderForm({ status: 'found', agent: AGENT_RECHERCHE })

    expect(screen.getByText('Jeanne Dupont')).toBeInTheDocument()
    expect(screen.getByText('Responsable recrutement')).toBeInTheDocument()
    expect(screen.getByText('jeanne.dupont@example.com')).toBeInTheDocument()
    expect(screen.queryByRole('textbox', { name: /nom|prénom/i })).not.toBeInTheDocument()
  })

  it('attaches the user as agent by default', async () => {
    const user = setupUser()
    const { emitted } = renderForm({ status: 'found', agent: AGENT_RECHERCHE })

    await user.click(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' }))

    expect(emitted().add).toEqual([[{ role: 'agent', offre_role: 'lecteur' }]])
  })

  it('attaches the agent with the selected role', async () => {
    const user = setupUser()
    const { emitted } = renderForm({ status: 'found', agent: AGENT_RECHERCHE })

    await user.click(screen.getByRole('radio', { name: /^Superviseur/ }))
    await user.click(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' }))

    expect(emitted().add).toEqual([[{ role: 'superviseur' }]])
  })

  it('attaches the agent with the selected offre rights', async () => {
    const user = setupUser()
    const { emitted } = renderForm({ status: 'found', agent: AGENT_RECHERCHE })

    await user.click(screen.getByRole('radio', { name: 'Rédiger les offres' }))
    await user.click(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' }))

    expect(emitted().add).toEqual([[{ role: 'agent', offre_role: 'redacteur' }]])
  })

  it('drops the offre rights when the user becomes superviseur', async () => {
    const user = setupUser()
    const { emitted } = renderForm({ status: 'found', agent: AGENT_RECHERCHE })

    await user.click(screen.getByRole('radio', { name: 'Rédiger et publier les offres' }))
    await user.click(screen.getByRole('radio', { name: /^Superviseur/ }))
    expect(screen.queryByRole('radio', { name: 'Rédiger et publier les offres' })).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' }))

    expect(emitted().add).toEqual([[{ role: 'superviseur' }]])
  })

  it('attaches the user with the imposed role, without offering a choice', async () => {
    const user = setupUser()
    const { emitted } = renderForm({ status: 'found', agent: AGENT_RECHERCHE, role: 'superviseur' })

    expect(screen.queryByRole('radio')).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' }))

    expect(emitted().add).toEqual([[{ role: 'superviseur' }]])
  })

  it('disables the submission until the search has answered', () => {
    renderForm()

    expect(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' })).toBeDisabled()
  })

  it('creates and adds the member when no account matches', async () => {
    const user = setupUser()
    const { emitted } = renderForm({ status: 'not-found' })

    expect(screen.getByText(/Aucun compte ne correspond à ce courriel\./)).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Créer et ajouter' }))

    expect(emitted().add).toEqual([[{ role: 'agent', offre_role: 'lecteur' }]])
  })

  it('asks for a reset when the email changes after a search', async () => {
    const { emitted } = renderForm({ status: 'found', agent: AGENT_RECHERCHE })

    await fireEvent.update(emailInput(), 'autre.agent@example.com')

    expect(emitted().reset).toHaveLength(1)
  })
})
