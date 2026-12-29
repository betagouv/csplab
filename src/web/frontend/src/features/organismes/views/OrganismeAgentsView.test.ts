import type { AgentOrganisme, SetAgentRolePayload, SoleResponsableRecrutement, UpdateAgentRolePayload } from '../types'
import { screen, within } from '@testing-library/vue'
import { describe, expect, it, vi } from 'vitest'
import { AGENT_RECHERCHE, CREATED_AGENT, NOUVEL_AGENT } from '@/test/fixtures/agents'
import { AGENT_ORGANISME } from '@/test/fixtures/organismes'
import { MTE_UUID } from '@/test/fixtures/utilisateur'
import { agentCreation, agentSearch, agentSearchEmpty, agentSearchFailure } from '@/test/handlers/agents'
import { apiError } from '@/test/handlers/http'
import {
  organismeAgentAddition,
  organismeAgentAdditionFailure,
  organismeAgents,
  organismeAgentUpdate,
  organismeAgentUpdateFailure,
  soleResponsableRecrutements,
  soleResponsableRecrutementsFailure,
} from '@/test/handlers/organismes'
import { renderWithApp, setupUser, withToaster } from '@/test/render'
import { server } from '@/test/server'
import OrganismeAgentsView from './OrganismeAgentsView.vue'

const NOUVEL_AGENT_ORGANISME: AgentOrganisme = {
  ...AGENT_ORGANISME,
  uuid: NOUVEL_AGENT.uuid,
  nom: NOUVEL_AGENT.nom,
  prenom: NOUVEL_AGENT.prenom,
  email: NOUVEL_AGENT.email,
  poste: NOUVEL_AGENT.intitule_poste,
}

const CREATED_AGENT_ORGANISME: AgentOrganisme = {
  ...AGENT_ORGANISME,
  uuid: CREATED_AGENT.uuid,
  nom: CREATED_AGENT.nom,
  prenom: CREATED_AGENT.prenom,
  email: CREATED_AGENT.email,
  poste: CREATED_AGENT.intitule_poste,
}

const Host = withToaster(OrganismeAgentsView, { organismeUuid: MTE_UUID })

function additionSpy() {
  return vi.fn<(organismeUuid: string, payload: SetAgentRolePayload) => void>()
}

function updateSpy() {
  return vi.fn<(organismeUuid: string, payload: UpdateAgentRolePayload) => void>()
}

function listAfterAddition(agent: AgentOrganisme) {
  server.use(organismeAgents([AGENT_ORGANISME, agent]))
}

function watchAgentLoads() {
  const loads = vi.fn()
  server.use(organismeAgents([AGENT_ORGANISME], loads))
  return loads
}

async function renderView() {
  const view = await renderWithApp(Host)
  await screen.findByRole('button', { name: 'Actions pour Jeanne Dupont' })
  return view
}

async function searchFromAttachDrawer(user: ReturnType<typeof setupUser>, email: string) {
  await user.click(screen.getByRole('button', { name: 'Ajouter un utilisateur' }))
  await user.type(await screen.findByRole('searchbox', { name: /^Courriel/ }), email)
  await user.click(screen.getByRole('button', { name: 'Rechercher' }))
}

async function chooseAction(user: ReturnType<typeof setupUser>, action: string) {
  await user.click(screen.getByRole('button', { name: 'Actions pour Jeanne Dupont' }))
  await user.click(await screen.findByRole('menuitem', { name: action }))
}

async function openRevocation(user: ReturnType<typeof setupUser>) {
  await chooseAction(user, 'Révoquer')
  return screen.findByRole('dialog', { name: 'Révoquer les accès' })
}

async function findEnabledRevokeButton() {
  const button = await screen.findByRole('button', { name: 'Révoquer les accès' })
  await vi.waitFor(() => expect(button).toBeEnabled())
  return button
}

function holdSoleResponsableCheck(recrutements: SoleResponsableRecrutement[] = []) {
  let finish: (() => void) | undefined
  server.use(soleResponsableRecrutements(recrutements, () => new Promise((resolve) => {
    finish = resolve
  })))
  return {
    started: () => vi.waitFor(() => expect(finish).toBeDefined()),
    finish: () => finish!(),
  }
}

const ACCUEIL = { uuid: '22222222-2222-2222-2222-222222222222', title: 'Chargé d\'accueil' }
const SECRETARIAT = { uuid: '33333333-3333-3333-3333-333333333333', title: 'Secrétaire de mairie' }

describe('organismeAgentsView', () => {
  it('lists the accounts of the organisme', async () => {
    const loads = watchAgentLoads()
    await renderView()

    expect(screen.getByText(AGENT_ORGANISME.email)).toBeInTheDocument()
    expect(loads).toHaveBeenCalledWith(MTE_UUID)
  })

  it('surfaces a conflict on the email field when the agent is already attached, until the email changes', async () => {
    const user = setupUser()
    const loads = watchAgentLoads()
    server.use(organismeAgentAdditionFailure(409, apiError('agent_already_attached')))
    await renderView()

    await searchFromAttachDrawer(user, AGENT_RECHERCHE.email)
    await user.click(await screen.findByRole('button', { name: 'Ajouter l\'utilisateur' }))

    expect(await screen.findByText('Cet utilisateur est déjà rattaché à l\'organisme.')).toBeInTheDocument()
    expect(screen.getByRole('dialog')).toBeInTheDocument()
    await vi.waitFor(() => expect(loads).toHaveBeenCalledTimes(2))

    await user.type(screen.getByRole('searchbox', { name: /^Courriel/ }), 'x')
    expect(screen.queryByText('Cet utilisateur est déjà rattaché à l\'organisme.')).not.toBeInTheDocument()
  })

  it('attaches the account found by its email without creating one, then lists it among the accounts', async () => {
    const user = setupUser()
    const searched = vi.fn()
    const created = vi.fn()
    const sent = additionSpy()
    server.use(
      agentSearch(NOUVEL_AGENT, searched),
      agentCreation(CREATED_AGENT, created),
      organismeAgentAddition(NOUVEL_AGENT_ORGANISME, (...args) => {
        sent(...args)
        listAfterAddition(NOUVEL_AGENT_ORGANISME)
      }),
    )
    await renderView()

    await searchFromAttachDrawer(user, NOUVEL_AGENT.email)
    expect(await screen.findByText(NOUVEL_AGENT.intitule_poste)).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' }))

    expect(await screen.findByRole('heading', { name: 'Utilisateur ajouté' })).toBeInTheDocument()
    expect(await screen.findByText(NOUVEL_AGENT.email)).toBeInTheDocument()
    expect(searched).toHaveBeenCalledWith(MTE_UUID, NOUVEL_AGENT.email)
    expect(created).not.toHaveBeenCalled()
    expect(sent).toHaveBeenCalledWith(MTE_UUID, { agent_id: NOUVEL_AGENT.uuid, role: 'agent', offre_role: 'lecteur' })
  })

  it('creates the account then attaches it when the email matches nobody', async () => {
    const user = setupUser()
    const created = vi.fn()
    const sent = additionSpy()
    server.use(
      agentSearchEmpty(),
      agentCreation(CREATED_AGENT, created),
      organismeAgentAddition(CREATED_AGENT_ORGANISME, (...args) => {
        sent(...args)
        listAfterAddition(CREATED_AGENT_ORGANISME)
      }),
    )
    await renderView()

    await searchFromAttachDrawer(user, CREATED_AGENT.email)
    expect(await screen.findByText(/Aucun compte ne correspond à ce courriel/)).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Créer et ajouter' }))

    expect(await screen.findByRole('heading', { name: 'Utilisateur ajouté' })).toBeInTheDocument()
    expect(created).toHaveBeenCalledWith({ email: CREATED_AGENT.email, organisme_id: MTE_UUID })
    expect(sent).toHaveBeenCalledWith(MTE_UUID, { agent_id: CREATED_AGENT.uuid, role: 'agent', offre_role: 'lecteur' })
    await screen.findByRole('cell', { name: CREATED_AGENT.email })
  })

  it('replaces the found account with the creation notice when the next email matches nobody', async () => {
    const user = setupUser()
    await renderView()

    await searchFromAttachDrawer(user, AGENT_RECHERCHE.email)
    await screen.findByText(AGENT_RECHERCHE.intitule_poste)
    server.use(agentSearchEmpty())
    const email = screen.getByRole('searchbox', { name: /^Courriel/ })
    await user.clear(email)
    await user.type(email, CREATED_AGENT.email)
    await user.click(screen.getByRole('button', { name: 'Rechercher' }))

    expect(await screen.findByText(/Aucun compte ne correspond à ce courriel/)).toBeInTheDocument()
    expect(screen.queryByText(AGENT_RECHERCHE.intitule_poste)).not.toBeInTheDocument()
  })

  it('tells the user when the search fails and lets them search again', async () => {
    const user = setupUser()
    server.use(agentSearchFailure(500))
    await renderView()

    await searchFromAttachDrawer(user, AGENT_RECHERCHE.email)

    expect(await screen.findByRole('heading', { name: 'La recherche a échoué' })).toBeInTheDocument()
    expect(screen.getByRole('searchbox', { name: /^Courriel/ })).toBeEnabled()
    expect(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' })).toBeDisabled()
  })

  it('does not offer the creation when the search answers not found for the organisme', async () => {
    const user = setupUser()
    server.use(agentSearchFailure(404))
    await renderView()

    await searchFromAttachDrawer(user, CREATED_AGENT.email)

    expect(await screen.findByRole('heading', { name: 'La recherche a échoué' })).toBeInTheDocument()
    expect(screen.queryByText(/Aucun compte ne correspond à ce courriel/)).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Créer et ajouter' })).not.toBeInTheDocument()
  })

  it('keeps the created account when attaching it fails, and attaches it on retry without a second creation', async () => {
    const user = setupUser()
    const created = vi.fn()
    const sent = additionSpy()
    server.use(agentSearchEmpty(), agentCreation(CREATED_AGENT, created), organismeAgentAdditionFailure(500))
    await renderView()

    await searchFromAttachDrawer(user, CREATED_AGENT.email)
    await user.click(await screen.findByRole('button', { name: 'Créer et ajouter' }))
    expect(await screen.findByRole('heading', { name: 'L\'ajout de l\'utilisateur a échoué' })).toBeInTheDocument()
    expect(screen.queryByText(/Aucun compte ne correspond à ce courriel/)).not.toBeInTheDocument()

    server.use(organismeAgentAddition(CREATED_AGENT_ORGANISME, sent))
    await user.click(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' }))

    expect(await screen.findByRole('heading', { name: 'Utilisateur ajouté' })).toBeInTheDocument()
    expect(created).toHaveBeenCalledTimes(1)
    expect(sent).toHaveBeenCalledWith(MTE_UUID, { agent_id: CREATED_AGENT.uuid, role: 'agent', offre_role: 'lecteur' })
  })

  it('keeps the add button disabled from the account creation until the account is attached', async () => {
    const user = setupUser()
    let finishCreation!: () => void
    let finishAttachment!: () => void
    server.use(
      agentSearchEmpty(),
      agentCreation(CREATED_AGENT, () => new Promise((resolve) => {
        finishCreation = resolve
      })),
      organismeAgentAddition(CREATED_AGENT_ORGANISME, () => new Promise((resolve) => {
        finishAttachment = resolve
      })),
    )
    await renderView()

    await searchFromAttachDrawer(user, CREATED_AGENT.email)
    const submit = await screen.findByRole('button', { name: 'Créer et ajouter' })
    await user.click(submit)
    await vi.waitFor(() => expect(finishCreation).toBeDefined())
    expect(submit).toBeDisabled()

    finishCreation()
    await vi.waitFor(() => expect(finishAttachment).toBeDefined())
    expect(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' })).toBeDisabled()

    finishAttachment()

    expect(await screen.findByRole('heading', { name: 'Utilisateur ajouté' })).toBeInTheDocument()
  })

  it('starts a new search each time the drawer opens', async () => {
    const user = setupUser()
    await renderView()

    await searchFromAttachDrawer(user, AGENT_RECHERCHE.email)
    await vi.waitFor(() => expect(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' })).toBeEnabled())
    await user.click(screen.getByRole('button', { name: 'Annuler' }))
    await user.click(screen.getByRole('button', { name: 'Ajouter un utilisateur' }))

    expect(await screen.findByRole('searchbox', { name: /^Courriel/ })).toHaveValue('')
    expect(screen.getByRole('button', { name: 'Ajouter l\'utilisateur' })).toBeDisabled()
  })

  it('revokes an account with its role and a revocation date after confirmation', async () => {
    const user = setupUser()
    const loads = watchAgentLoads()
    const sent = updateSpy()
    server.use(organismeAgentUpdate(AGENT_ORGANISME, sent))
    await renderView()

    await chooseAction(user, 'Révoquer')
    await user.click(await findEnabledRevokeButton())

    expect(await screen.findByRole('heading', { name: 'Utilisateur révoqué' })).toBeInTheDocument()
    expect(sent).toHaveBeenCalledWith(MTE_UUID, {
      agent_id: AGENT_ORGANISME.uuid,
      role: AGENT_ORGANISME.role,
      date_revocation: expect.any(String),
    })
    await vi.waitFor(() => expect(loads).toHaveBeenCalledTimes(2))
  })

  it('warns with their count and titles when the account is the sole responsable of several recrutements, without loading them for the list', async () => {
    const user = setupUser()
    const loads = vi.fn()
    server.use(soleResponsableRecrutements([ACCUEIL, SECRETARIAT], loads))
    await renderView()
    expect(loads).not.toHaveBeenCalled()

    const dialog = await openRevocation(user)

    expect(await within(dialog).findByRole('alert')).toHaveTextContent(
      'Jeanne Dupont est le seul responsable de 2 recrutements : Chargé d\'accueil, Secrétaire de mairie. Ils n\'auront plus de responsable.',
    )
    expect(loads).toHaveBeenCalledWith(MTE_UUID, AGENT_ORGANISME.uuid)
  })

  it('warns in the singular when the account is the sole responsable of one recrutement', async () => {
    const user = setupUser()
    server.use(soleResponsableRecrutements([ACCUEIL]))
    await renderView()

    const dialog = await openRevocation(user)

    expect(await within(dialog).findByRole('alert')).toHaveTextContent(
      'Jeanne Dupont est le seul responsable du recrutement Chargé d\'accueil. Il n\'aura plus de responsable.',
    )
  })

  it('keeps the revocation dialog unchanged when the account is the sole responsable of no recrutement', async () => {
    const user = setupUser()
    const loads = vi.fn()
    server.use(soleResponsableRecrutements([], loads))
    await renderView()

    const dialog = await openRevocation(user)
    await findEnabledRevokeButton()

    expect(loads).toHaveBeenCalled()
    expect(within(dialog).queryByRole('alert')).not.toBeInTheDocument()
    expect(dialog).toHaveAccessibleDescription(
      'Jeanne Dupont sera retiré de cet organisme et perdra immédiatement l\'accès à ses recrutements. '
      + 'Son compte restera actif et pourra être rattaché à nouveau ultérieurement.',
    )
  })

  it('keeps the revoke button disabled until the check answers', async () => {
    const user = setupUser()
    const check = holdSoleResponsableCheck([ACCUEIL])
    await renderView()

    const dialog = await openRevocation(user)
    await check.started()
    expect(within(dialog).getByRole('button', { name: 'Révoquer les accès' })).toBeDisabled()

    check.finish()

    await findEnabledRevokeButton()
    expect(within(dialog).getByRole('alert')).toBeInTheDocument()
  })

  it('disables the revoke button again when the dialog reopens, although the previous answer is cached', async () => {
    const user = setupUser()
    server.use(soleResponsableRecrutements([ACCUEIL]))
    await renderView()
    await openRevocation(user)
    await findEnabledRevokeButton()
    await user.click(screen.getByRole('button', { name: 'Annuler' }))
    const check = holdSoleResponsableCheck([ACCUEIL])

    const dialog = await openRevocation(user)
    await check.started()
    expect(within(dialog).getByRole('alert')).toHaveTextContent(ACCUEIL.title)
    expect(within(dialog).getByRole('button', { name: 'Révoquer les accès' })).toBeDisabled()

    check.finish()

    await findEnabledRevokeButton()
  })

  it('says the check failed and still revokes the account when the recrutements cannot be loaded', async () => {
    const user = setupUser()
    const sent = updateSpy()
    server.use(soleResponsableRecrutementsFailure(500), organismeAgentUpdate(AGENT_ORGANISME, sent))
    await renderView()

    const dialog = await openRevocation(user)
    const revokeButton = await findEnabledRevokeButton()
    expect(within(dialog).getByRole('alert')).toHaveTextContent(
      'Impossible de vérifier si Jeanne Dupont est le seul responsable de recrutements en cours.',
    )
    await user.click(revokeButton)

    expect(await screen.findByRole('heading', { name: 'Utilisateur révoqué' })).toBeInTheDocument()
    expect(sent).toHaveBeenCalled()
  })

  it('shows a pending account as an invitation and names it by its email in its actions, the revocation dialog and the toast', async () => {
    const user = setupUser()
    const pending: AgentOrganisme = { ...AGENT_ORGANISME, prenom: '', nom: '', pending: true }
    server.use(organismeAgents([pending]), organismeAgentUpdate(pending))
    await renderWithApp(Host)

    expect(await screen.findByText('Invitation en attente')).toBeInTheDocument()
    await user.click(await screen.findByRole('button', { name: `Actions pour ${pending.email}` }))
    await user.click(await screen.findByRole('menuitem', { name: 'Révoquer' }))
    expect(await screen.findByRole('dialog', { name: 'Révoquer les accès' })).toHaveAccessibleDescription(
      expect.stringContaining(`${pending.email} sera retiré de cet organisme`),
    )
    await user.click(await findEnabledRevokeButton())

    expect(await screen.findByText(`${pending.email} n'a plus accès à l'organisme.`)).toBeInTheDocument()
  })

  it('changes the role from the role drawer, then shows the new role among the accounts', async () => {
    const user = setupUser()
    const sent = updateSpy()
    server.use(organismeAgentUpdate({ ...AGENT_ORGANISME, role: 'superviseur' }, (...args) => {
      sent(...args)
      server.use(organismeAgents([{ ...AGENT_ORGANISME, role: 'superviseur' }]))
    }))
    await renderView()

    await chooseAction(user, 'Modifier le rôle')
    const save = await screen.findByRole('button', { name: 'Enregistrer les modifications' })
    expect(save).toBeDisabled()

    await user.click(screen.getByRole('radio', { name: /^Superviseur/ }))
    await user.click(save)

    expect(await screen.findByRole('heading', { name: 'Rôle modifié' })).toBeInTheDocument()
    expect(await screen.findByRole('cell', { name: 'Superviseur' })).toBeInTheDocument()
    expect(sent).toHaveBeenCalledWith(MTE_UUID, { agent_id: AGENT_ORGANISME.uuid, role: 'superviseur' })
  })

  it('changes only the offre rights of an agent, starting from the current ones', async () => {
    const user = setupUser()
    const sent = updateSpy()
    const redacteur: AgentOrganisme = { ...AGENT_ORGANISME, offre_role: 'redacteur' }
    const publicateur: AgentOrganisme = { ...AGENT_ORGANISME, offre_role: 'publicateur' }
    server.use(organismeAgents([redacteur]), organismeAgentUpdate(publicateur, (...args) => {
      sent(...args)
      server.use(organismeAgents([publicateur]))
    }))
    await renderView()
    expect(screen.getByRole('cell', { name: 'Agent · rédige les offres' })).toBeInTheDocument()

    await chooseAction(user, 'Modifier le rôle')
    expect(await screen.findByRole('radio', { name: 'Rédiger les offres' })).toBeChecked()
    await user.click(screen.getByRole('radio', { name: 'Rédiger et publier les offres' }))
    await user.click(screen.getByRole('button', { name: 'Enregistrer les modifications' }))

    expect(await screen.findByRole('cell', { name: 'Agent · rédige et publie les offres' })).toBeInTheDocument()
    expect(sent).toHaveBeenCalledWith(MTE_UUID, { agent_id: AGENT_ORGANISME.uuid, role: 'agent', offre_role: 'publicateur' })
  })

  it('tells the user when the role change fails and keeps the drawer open', async () => {
    const user = setupUser()
    const loads = watchAgentLoads()
    server.use(organismeAgentUpdateFailure(500))
    await renderView()

    await chooseAction(user, 'Modifier le rôle')
    await user.click(await screen.findByRole('radio', { name: /^Superviseur/ }))
    await user.click(screen.getByRole('button', { name: 'Enregistrer les modifications' }))

    expect(await screen.findByRole('heading', { name: 'La modification du rôle a échoué' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Enregistrer les modifications' })).toBeInTheDocument()
    await vi.waitFor(() => expect(loads).toHaveBeenCalledTimes(2))
  })
})
