import { PiniaColada } from '@pinia/colada'
import { render, screen, within } from '@testing-library/vue'
import { createPinia } from 'pinia'
import { beforeEach, describe, expect, it, onTestFinished, vi } from 'vitest'
import { createRouter, createWebHistory, RouterView } from 'vue-router'
import { getMe } from '@/api/utilisateur'
import { routes } from '@/router/routes'
import {
  ACTIVITE,
  CANDIDATURE_ALICE,
  CANDIDATURE_BRUNO,
  CANDIDATURE_LISTE,
  candidatureDetail,
  ETAPE_ENTRETIEN,
  ETAPE_RECEPTION,
  ETAPE_REFUS,
  etapeChangeBody,
  KANBAN_PATH,
  NOTE,
  ORGANISME_UUID,
  RECRUTEMENT_UUID,
  USER_ORGANISME,
} from '@/test/fixtures/candidatures'
import { CONVERSATION, REPLY } from '@/test/fixtures/messages'
import { TAG_SYNTHESIS, TAG_TO_RECALL } from '@/test/fixtures/tags'
import { makeUser } from '@/test/fixtures/utilisateur'
import { candidature, candidatureActivites, candidatureFailure, candidatureListe, candidatureNotes, candidatureTagAddition, etapeChange, etapeChangeFailure, motifRefusUpdate, noteCreation, noteTagAddition } from '@/test/handlers/candidatures'
import { conversationCreation, reply } from '@/test/handlers/messages'
import { tags } from '@/test/handlers/tags'
import { setupUser, withToaster } from '@/test/render'
import { server } from '@/test/server'

const CANDIDATURE_INCONNUE = 'dddddddd-0001-0001-0001-000000000099'

// Web history: closing the panel depends on the browser history state.
async function renderPanel(paths: string[]) {
  window.history.replaceState(null, '', '/')
  const router = createRouter({ history: createWebHistory(), routes })
  await router.replace(paths[0])
  for (const path of paths.slice(1)) {
    await router.push(path)
  }

  render(withToaster(RouterView), {
    global: { plugins: [createPinia(), PiniaColada, router] },
  })
  return { router, panel: await screen.findByRole('dialog') }
}

const REFUSEE = {
  ...candidatureDetail(CANDIDATURE_ALICE),
  etape_actuelle: { uuid: ETAPE_REFUS, nom: 'Refus' },
  motif_refus: { value: 'experience_insuffisante' as const, label: 'Expérience insuffisante' },
}

function watchEtapeChanges() {
  const sent = vi.fn()
  const loads = vi.fn()
  server.use(etapeChange(undefined, sent), candidatureListe(CANDIDATURE_LISTE, loads))
  return { sent, reloaded: () => vi.waitFor(() => expect(loads).toHaveBeenCalledTimes(2)) }
}

// The server keeps the candidature at the étape it was last moved to, by this user or by someone else.
function serveAliceAt(etapeUuid: string, onListeRequest?: () => void) {
  const etape = CANDIDATURE_LISTE.etapes.find(({ uuid }) => uuid === etapeUuid)!
  server.use(
    candidatureListe({
      ...CANDIDATURE_LISTE,
      results: CANDIDATURE_LISTE.results.map(row => row.uuid === CANDIDATURE_ALICE ? { ...row, etape } : row),
    }, onListeRequest),
    candidature(candidatureUuid => candidatureUuid === CANDIDATURE_ALICE
      ? { ...candidatureDetail(candidatureUuid), etape_actuelle: { uuid: etape.uuid, nom: etape.nom } }
      : candidatureDetail(candidatureUuid)),
  )
}

async function moveToEntretien(user: ReturnType<typeof setupUser>) {
  await user.click(await screen.findByRole('button', { name: 'Changer d\'étape' }))
  await user.click(await screen.findByRole('radio', { name: 'Entretien' }))
  await user.click(screen.getByRole('button', { name: 'Valider' }))
}

function reopenButton() {
  return screen.findByRole('button', { name: 'Revenir à cette candidature' })
}

function closeButton() {
  return screen.getByRole('button', { name: 'Fermer la candidature' })
}

describe('candidaturePanelView', () => {
  beforeEach(() => {
    vi.mocked(getMe).mockResolvedValue(makeUser([USER_ORGANISME]))
  })

  it('shows who applies, to which offer and at which stage from the candidature detail', async () => {
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    expect(await within(panel).findByRole('heading', { name: 'Alice Dupont' })).toBeInTheDocument()
    expect(within(panel).getByText('Chargé de mission')).toBeInTheDocument()
    expect(within(panel).getByText(/Candidature il y a \d+ jours/)).toBeInTheDocument()
    expect(within(panel).getByText('candidat@example.com')).toBeInTheDocument()
    expect(within(panel).getByText('Réception des candidatures')).toBeInTheDocument()
  })

  it('lets a user who manages tags add one from the follow-up column', async () => {
    server.use(candidature(candidatureUuid => ({
      ...candidatureDetail(candidatureUuid),
      tags: [TAG_TO_RECALL],
      authorized_actions: ['manage_tag_on_application'],
    })))
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    const suivi = within(await within(panel).findByRole('complementary', { name: 'Suivi de la candidature' }))
    const etiquettes = within(await suivi.findByRole('region', { name: 'Étiquettes' }))
    expect(etiquettes.getByText('À rappeler')).toBeInTheDocument()
    expect(etiquettes.getByRole('button', { name: 'Ajouter une étiquette à la candidature' })).toBeInTheDocument()
  })

  it('shows the tags of the candidature without the add button to a user who cannot manage them', async () => {
    server.use(candidature(candidatureUuid => ({ ...candidatureDetail(candidatureUuid), tags: [TAG_TO_RECALL] })))
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    const suivi = within(await within(panel).findByRole('complementary', { name: 'Suivi de la candidature' }))
    const etiquettes = within(await suivi.findByRole('region', { name: 'Étiquettes' }))
    expect(etiquettes.getByText('À rappeler')).toBeInTheDocument()
    expect(etiquettes.queryByRole('button', { name: 'Ajouter une étiquette à la candidature' })).not.toBeInTheDocument()
  })

  it('shows why a refused candidature was refused in the follow-up column', async () => {
    server.use(candidature(() => REFUSEE))
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    const suivi = within(await within(panel).findByRole('complementary', { name: 'Suivi de la candidature' }))
    const motif = within(await suivi.findByRole('region', { name: 'Motif de refus' }))
    expect(motif.getByText('Expérience insuffisante')).toBeInTheDocument()
  })

  it('offers neither the stage change nor the motif edit without the right to change stages', async () => {
    server.use(candidature(() => ({ ...REFUSEE, authorized_actions: [] })))
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    expect(await within(panel).findByRole('region', { name: 'Motif de refus' })).toBeInTheDocument()
    expect(within(panel).queryByRole('button', { name: 'Changer d\'étape' })).not.toBeInTheDocument()
    expect(within(panel).queryByRole('button', { name: 'Actions sur le motif de refus' })).not.toBeInTheDocument()
  })

  it('offers the motif edit only with the right to edit the motif', async () => {
    server.use(candidature(() => ({ ...REFUSEE, authorized_actions: ['change_etape_candidatures'] })))
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    expect(await within(panel).findByRole('button', { name: 'Changer d\'étape' })).toBeInTheDocument()
    expect(within(panel).queryByRole('button', { name: 'Actions sur le motif de refus' })).not.toBeInTheDocument()
  })

  it('changes the motif of a refused candidature without moving it', async () => {
    const user = setupUser()
    const sent = vi.fn()
    server.use(
      candidature(() => REFUSEE),
      motifRefusUpdate((...args) => {
        sent(...args)
        server.use(candidature(() => ({ ...REFUSEE, motif_refus: { value: 'autre', label: 'Autre' } })))
      }),
    )
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    await user.click(await within(panel).findByRole('button', { name: 'Actions sur le motif de refus' }))
    await user.click(await screen.findByRole('menuitem', { name: 'Modifier le motif de refus' }))
    const dialog = within(await screen.findByRole('dialog', { name: 'Modifier le motif de refus' }))
    await user.click(dialog.getByRole('combobox', { name: /Motif de refus/ }))
    await user.click(await screen.findByRole('option', { name: 'Autre' }))
    await user.click(dialog.getByRole('button', { name: 'Enregistrer le motif' }))

    const motif = within(within(panel).getByRole('region', { name: 'Motif de refus' }))
    expect(await motif.findByText('Autre')).toBeInTheDocument()
    expect(sent).toHaveBeenCalledWith(CANDIDATURE_ALICE, { motif_refus: 'autre' })
  })

  it('names the document after the tab and the candidat', async () => {
    await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/notes`])

    await vi.waitFor(() => expect(document.title).toBe('Notes - Alice Dupont'))
  })

  it('opens on the candidature tab, with the follow-up column beside it', async () => {
    const { router, panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    expect(await within(panel).findByRole('tab', { name: 'Candidature', selected: true })).toBeInTheDocument()
    expect(router.currentRoute.value.meta.tab).toBe('candidature')
    const suivi = within(within(panel).getByRole('complementary', { name: 'Suivi de la candidature' }))
    expect(await suivi.findByRole('heading', { name: 'Dernières activités' })).toBeInTheDocument()
    expect(suivi.getByRole('heading', { name: 'Ajouter une note' })).toBeInTheDocument()
  })

  it('refreshes the latest activities once a note is saved', async () => {
    server.use(noteCreation(() => server.use(candidatureActivites([ACTIVITE]))))
    const user = setupUser()
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])
    const suivi = within(await within(panel).findByRole('complementary', { name: 'Suivi de la candidature' }))
    await suivi.findByText('La candidature n\'a aucune activité')

    await user.type(suivi.getByRole('textbox', { name: 'Ajouter une note' }), 'À rappeler')
    await user.click(suivi.getByRole('button', { name: 'Enregistrer la note' }))

    expect(await suivi.findByRole('listitem')).toHaveTextContent('Marie Dupont a ajouté une note')
  })

  it('refreshes the latest activities once a tag is added to the candidature', async () => {
    server.use(
      candidature(candidatureUuid => ({ ...candidatureDetail(candidatureUuid), authorized_actions: ['manage_tag_on_application'] })),
      candidatureTagAddition(() => server.use(candidatureActivites([{ ...ACTIVITE, event_name: 'CandidatureEtiquettePosee', details: { name: TAG_TO_RECALL.name } }]))),
    )
    const user = setupUser()
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])
    const suivi = within(await within(panel).findByRole('complementary', { name: 'Suivi de la candidature' }))
    await suivi.findByText('La candidature n\'a aucune activité')

    await user.click(await suivi.findByRole('button', { name: 'Ajouter une étiquette à la candidature' }))
    await user.click(await screen.findByRole('button', { name: `Ajouter l'étiquette ${TAG_TO_RECALL.name}` }))

    expect(await suivi.findByRole('listitem')).toHaveTextContent(`Marie Dupont a ajouté l'étiquette ${TAG_TO_RECALL.name}`)
  })

  it('refreshes the latest activities once a tag is added to a note', async () => {
    server.use(
      candidatureNotes([NOTE]),
      tags([TAG_SYNTHESIS]),
      noteTagAddition(() => server.use(candidatureActivites([{ ...ACTIVITE, event_name: 'NoteEtiquettePosee', details: { name: TAG_SYNTHESIS.name } }]))),
    )
    const user = setupUser()
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/notes`])
    const suivi = within(await within(panel).findByRole('complementary', { name: 'Suivi de la candidature' }))
    await suivi.findByText('La candidature n\'a aucune activité')

    await user.click(await within(panel).findByRole('button', { name: 'Actions sur la note de Marie Dupont' }))
    await user.click(await screen.findByRole('menuitem', { name: 'Ajouter une étiquette' }))
    await user.click(await screen.findByRole('button', { name: `Ajouter l'étiquette ${TAG_SYNTHESIS.name}` }))

    expect(await suivi.findByRole('listitem')).toHaveTextContent(`Marie Dupont a ajouté l'étiquette ${TAG_SYNTHESIS.name} à une note`)
  })

  it('refreshes the latest activities once a conversation is opened with the candidat', async () => {
    server.use(conversationCreation(CONVERSATION, () => server.use(candidatureActivites([{ ...ACTIVITE, event_name: 'ConversationCreee', conversation_subject: 'Convocation' }]))))
    const user = setupUser()
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/messages/nouveau`])
    await within(panel).findByText('La candidature n\'a aucune activité')

    await user.type(await within(panel).findByRole('textbox', { name: /Sujet de la conversation/ }), 'Convocation')
    await user.type(within(panel).getByRole('textbox', { name: 'Écrivez votre message' }), 'Bonjour')
    await user.click(within(panel).getByRole('button', { name: 'Envoyer' }))
    expect(await within(panel).findByRole('region', { name: 'Fil de discussion' })).toBeInTheDocument()
    await user.click(within(panel).getByRole('tab', { name: 'Candidature' }))

    const suivi = within(await within(panel).findByRole('complementary', { name: 'Suivi de la candidature' }))
    expect(await suivi.findByRole('listitem')).toHaveTextContent('Marie Dupont a ouvert le fil « Convocation »')
  })

  it('refreshes the latest activities once a reply is sent to the candidat', async () => {
    server.use(reply(REPLY, () => server.use(candidatureActivites([{ ...ACTIVITE, event_name: 'MessageCree', conversation_subject: CONVERSATION.objet }]))))
    const user = setupUser()
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/messages/${CONVERSATION.uuid}`])
    await within(panel).findByText('La candidature n\'a aucune activité')

    await user.type(await within(panel).findByRole('textbox', { name: 'Écrivez votre message' }), REPLY.content)
    await user.click(within(panel).getByRole('button', { name: 'Envoyer' }))
    expect(await within(panel).findByText(REPLY.content)).toBeInTheDocument()
    await user.click(within(panel).getByRole('tab', { name: 'Candidature' }))

    const suivi = within(await within(panel).findByRole('complementary', { name: 'Suivi de la candidature' }))
    expect(await suivi.findByRole('listitem')).toHaveTextContent(`Marie Dupont a envoyé un message dans le fil « ${CONVERSATION.objet} »`)
  })

  it('loads the next candidature of the column ahead and moves to it from the bottom bar', async () => {
    const requested = vi.fn()
    server.use(candidature((candidatureUuid) => {
      requested(candidatureUuid)
      return candidatureDetail(candidatureUuid)
    }))
    const user = setupUser()
    const { router } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])
    const navigation = within(await screen.findByRole('navigation', { name: 'Navigation entre les candidatures de l\'étape' }))

    expect(await navigation.findByText('Candidature 1 sur 2')).toBeInTheDocument()
    await vi.waitFor(() => expect(requested).toHaveBeenCalledWith(CANDIDATURE_BRUNO))
    expect(navigation.getByText('Étape : Réception des candidatures')).toBeInTheDocument()
    expect(navigation.getByRole('button', { name: 'Précédent' })).toBeDisabled()

    await user.click(navigation.getByRole('button', { name: 'Suivant' }))

    await vi.waitFor(() => expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_BRUNO))
    expect(await navigation.findByText('Candidature 2 sur 2')).toBeInTheDocument()
    expect(navigation.getByRole('button', { name: 'Suivant' })).toBeDisabled()
  })

  it('moves back to the previous candidature of the column from the bottom bar', async () => {
    const user = setupUser()
    const { router } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_BRUNO}`])
    const navigation = within(await screen.findByRole('navigation', { name: 'Navigation entre les candidatures de l\'étape' }))
    expect(await navigation.findByText('Candidature 2 sur 2')).toBeInTheDocument()

    await user.click(navigation.getByRole('button', { name: 'Précédent' }))

    await vi.waitFor(() => expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_ALICE))
    expect(await navigation.findByText('Candidature 1 sur 2')).toBeInTheDocument()
  })

  it('moves the candidature to another stage and opens the next one of its column', async () => {
    const { sent, reloaded } = watchEtapeChanges()
    const user = setupUser()
    const { router } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    await user.click(await screen.findByRole('button', { name: 'Changer d\'étape' }))
    expect(await screen.findByRole('radio', { name: /^Réception des candidatures\s*Étape actuelle$/ })).toBeDisabled()
    await user.click(screen.getByRole('radio', { name: 'Entretien' }))
    await user.click(screen.getByRole('button', { name: 'Valider' }))

    await vi.waitFor(() => expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_BRUNO))
    expect(await screen.findByRole('heading', { name: 'La candidature d\'Alice Dupont est passée à l\'étape Entretien' })).toBeInTheDocument()
    expect(sent).toHaveBeenCalledWith(ORGANISME_UUID, RECRUTEMENT_UUID, etapeChangeBody(ETAPE_ENTRETIEN, [CANDIDATURE_ALICE]))
    await reloaded()
  })

  it('replaces the previous success toast when candidatures are moved one after the other', async () => {
    const user = setupUser()
    const { router } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    await moveToEntretien(user)
    expect(await screen.findByText('La candidature d\'Alice Dupont est passée à l\'étape Entretien')).toBeInTheDocument()
    await vi.waitFor(() => expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_BRUNO))

    await moveToEntretien(user)

    expect(await screen.findByText('La candidature de Bruno Martin est passée à l\'étape Entretien')).toBeInTheDocument()
    expect(screen.queryByText('La candidature d\'Alice Dupont est passée à l\'étape Entretien')).not.toBeInTheDocument()
  })

  it('comes back to the moved candidature from the toast, at the stage someone else gave it since', async () => {
    const reloaded = vi.fn()
    server.use(etapeChange(undefined, () => serveAliceAt(ETAPE_ENTRETIEN, reloaded)))
    const user = setupUser()
    const { router, panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])
    await moveToEntretien(user)
    const reopen = await reopenButton()
    expect(await within(panel).findByRole('heading', { name: 'Bruno Martin' })).toBeInTheDocument()
    await vi.waitFor(() => expect(reloaded).toHaveBeenCalled())

    serveAliceAt(ETAPE_RECEPTION)
    await user.click(reopen)

    expect(await within(panel).findByRole('heading', { name: 'Alice Dupont' })).toBeInTheDocument()
    expect(await within(panel).findByText('Candidature 1 sur 2')).toBeInTheDocument()
    expect(within(panel).getByText('Étape : Réception des candidatures')).toBeInTheDocument()
    expect(router.currentRoute.value.name).toBe('recrutement-candidature')
  })

  it('keeps the way back to the moved candidature on screen for ten seconds', async () => {
    const user = setupUser()
    await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])
    await screen.findByRole('button', { name: 'Changer d\'étape' })
    vi.useFakeTimers({ shouldAdvanceTime: true })
    onTestFinished(() => void vi.useRealTimers())
    await moveToEntretien(user)
    const reopen = await reopenButton()

    await vi.advanceTimersByTimeAsync(9000)
    expect(reopen).toBeInTheDocument()
    await vi.advanceTimersByTimeAsync(1000)

    expect(reopen).not.toBeInTheDocument()
  })

  it('reopens the panel closed after the last candidature of the column', async () => {
    const user = setupUser()
    const { router } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_BRUNO}/notes`])
    await moveToEntretien(user)
    await vi.waitFor(() => expect(router.currentRoute.value.path).toBe(KANBAN_PATH))

    await user.click(await reopenButton())

    const panel = within(await screen.findByRole('dialog', { name: 'Bruno Martin' }))
    expect(await panel.findByRole('tab', { name: 'Candidature', selected: true })).toBeInTheDocument()
  })

  it('asks for confirmation before refusing the candidature', async () => {
    const { sent, reloaded } = watchEtapeChanges()
    const user = setupUser()
    const { router } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    await user.click(await screen.findByRole('button', { name: 'Changer d\'étape' }))
    await user.click(await screen.findByRole('radio', { name: 'Refus' }))
    await user.click(screen.getByRole('button', { name: 'Valider' }))

    const dialog = within(await screen.findByRole('dialog', { name: 'Refus de candidature' }))
    expect(sent).not.toHaveBeenCalled()
    expect(dialog.getByRole('button', { name: 'Valider le refus' })).toBeDisabled()

    await user.click(dialog.getByRole('combobox', { name: /Motif de refus/ }))
    await user.click(await screen.findByRole('option', { name: 'Expérience insuffisante' }))
    await user.click(dialog.getByRole('button', { name: 'Valider le refus' }))

    await vi.waitFor(() => expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_BRUNO))
    expect(await screen.findByRole('heading', { name: 'La candidature d\'Alice Dupont est passée à l\'étape Refus' })).toBeInTheDocument()
    expect(sent).toHaveBeenCalledWith(ORGANISME_UUID, RECRUTEMENT_UUID, etapeChangeBody(ETAPE_REFUS, [CANDIDATURE_ALICE], 'experience_insuffisante'))
    await reloaded()
  })

  it.each([
    ['the server rejects the move', etapeChangeFailure(500), 'Le changement d\'étape a échoué'],
    ['the server leaves the candidature at its stage', etapeChange({ reussites: [], echecs: [{ candidature_uuid: CANDIDATURE_ALICE, raison: 'conflit' }] }), 'Certaines candidatures n\'ont pas changé d\'étape'],
  ])('does not announce the move when %s', async (_case, handler, message) => {
    const user = setupUser()
    server.use(handler)
    await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    await user.click(await screen.findByRole('button', { name: 'Changer d\'étape' }))
    await user.click(await screen.findByRole('radio', { name: 'Entretien' }))
    await user.click(screen.getByRole('button', { name: 'Valider' }))

    expect(await screen.findByRole('heading', { name: message })).toBeInTheDocument()
    expect(screen.queryByText(/est passée à l'étape/)).not.toBeInTheDocument()
  })

  it.each([
    ['documents', 'Documents'],
    ['notes', 'Notes'],
  ])('opens the %s tab from its own address', async (segment, label) => {
    const { router, panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/${segment}`])

    expect(await within(panel).findByRole('tab', { name: label, selected: true })).toBeInTheDocument()
    expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_ALICE)
  })

  it('opens the history tab from its own address, with the full width', async () => {
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/historique`])

    expect(await within(panel).findByRole('tab', { name: 'Historique d\'activité', selected: true })).toBeInTheDocument()
    expect(within(panel).queryByRole('complementary', { name: 'Suivi de la candidature' })).not.toBeInTheDocument()
  })

  it('shows the latest activities when the history tab is opened again', async () => {
    server.use(candidatureActivites([ACTIVITE]))
    const user = setupUser()
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/historique`])
    expect(await within(panel).findByRole('heading', { name: '1 activité récente' })).toBeInTheDocument()

    await user.click(within(panel).getByRole('tab', { name: 'Messages' }))
    await vi.waitFor(() => expect(within(panel).queryByRole('heading', { name: '1 activité récente' })).not.toBeInTheDocument())
    server.use(candidatureActivites([{ ...ACTIVITE, event_name: 'MessageCree' }, ACTIVITE]))
    await user.click(within(panel).getByRole('tab', { name: 'Historique d\'activité' }))

    expect(await within(panel).findByRole('heading', { name: '2 activités récentes' })).toBeInTheDocument()
  })

  it('shows the access message when the candidature detail answers not found', async () => {
    server.use(candidatureFailure(CANDIDATURE_INCONNUE, 404))
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_INCONNUE}`])

    expect(await within(panel).findByText('Cette candidature n\'est pas accessible.')).toBeInTheDocument()
    expect(within(panel).getByText('Elle n\'existe pas ou ne vous est pas accessible. Contactez le superviseur de votre organisme si besoin.')).toBeInTheDocument()
    expect(await within(panel).findByRole('heading', { name: 'Candidature' })).toBeInTheDocument()
    expect(document.title).toBe('Candidature')
  })

  it.each([
    ['opened from the kanban', [KANBAN_PATH, `${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`]],
    ['opened directly', [`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`]],
    ['left on another tab', [KANBAN_PATH, `${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/messages`]],
  ])('closes to the kanban when %s', async (_, paths) => {
    const user = setupUser()
    const { router } = await renderPanel(paths)

    await user.click(closeButton())

    await vi.waitFor(() => expect(router.currentRoute.value.name).toBe('recrutement-candidatures-kanban'))
  })

  it('gives the messages tab its own address and the full width', async () => {
    const user = setupUser()
    const { router, panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    await user.click(await within(panel).findByRole('tab', { name: 'Messages' }))

    await vi.waitFor(() =>
      expect(router.currentRoute.value.path).toBe(`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/messages`),
    )
    expect(await within(panel).findByRole('tab', { name: 'Messages', selected: true })).toBeInTheDocument()
    expect(within(panel).queryByRole('complementary', { name: 'Suivi de la candidature' })).not.toBeInTheDocument()
  })

  it('returns to the previous tab on browser back', async () => {
    const user = setupUser()
    const { router, panel } = await renderPanel([KANBAN_PATH, `${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])

    await user.click(await within(panel).findByRole('tab', { name: 'Messages' }))
    await vi.waitFor(() => expect(router.currentRoute.value.meta.tab).toBe('messages'))

    router.back()

    await vi.waitFor(() => expect(router.currentRoute.value.meta.tab).toBe('candidature'))
  })

  it('keeps the latest activities but hides the follow-up note field on the notes tab', async () => {
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/notes`])

    expect(await within(panel).findByRole('tab', { name: 'Notes', selected: true })).toBeInTheDocument()
    const suivi = within(within(panel).getByRole('complementary', { name: 'Suivi de la candidature' }))
    expect(await suivi.findByRole('heading', { name: 'Dernières activités' })).toBeInTheDocument()
    expect(suivi.queryByRole('textbox', { name: 'Ajouter une note' })).not.toBeInTheDocument()
  })

  describe('with a note being typed', () => {
    async function renderWithNote() {
      const user = setupUser()
      const view = await renderPanel([KANBAN_PATH, `${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])
      const note = await within(view.panel).findByRole('textbox', { name: 'Ajouter une note' })
      await user.type(note, 'À rappeler')
      return { ...view, user, note }
    }

    function unsavedDialog() {
      return screen.findByRole('dialog', { name: 'Modifications non enregistrées' })
    }

    it.each([
      ['closing the panel', () => closeButton()],
      ['moving to the next candidature', () => screen.getByRole('button', { name: 'Suivant' })],
    ])('asks before %s and stays when the user keeps editing', async (_case, control) => {
      const { user, router, note } = await renderWithNote()

      await user.click(control())
      const dialogElement = await unsavedDialog()
      expect(dialogElement).toHaveAccessibleDescription('Si vous quittez maintenant, votre saisie sera perdue.')
      const dialog = within(dialogElement)
      await user.click(dialog.getByRole('button', { name: 'Reprendre la modification' }))

      await vi.waitFor(() => expect(screen.queryByRole('dialog', { name: 'Modifications non enregistrées' })).not.toBeInTheDocument())
      expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_ALICE)
      expect(note).toHaveValue('À rappeler')
    })

    it('asks before coming back to a moved candidature from the toast', async () => {
      const user = setupUser()
      const { router, panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`])
      await moveToEntretien(user)
      const reopen = await reopenButton()
      await within(panel).findByRole('heading', { name: 'Bruno Martin' })
      await user.type(await within(panel).findByRole('textbox', { name: 'Ajouter une note' }), 'À rappeler')

      await user.click(reopen)
      const dialog = within(await unsavedDialog())
      expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_BRUNO)
      await user.click(dialog.getByRole('button', { name: 'Quitter sans enregistrer' }))

      await vi.waitFor(() => expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_ALICE))
    })

    it('leaves without the note when the user confirms', async () => {
      const { user, router, note } = await renderWithNote()

      await user.click(screen.getByRole('button', { name: 'Suivant' }))
      await user.click(within(await unsavedDialog()).getByRole('button', { name: 'Quitter sans enregistrer' }))

      await vi.waitFor(() => expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_BRUNO))
      expect(note).toHaveValue('')
    })

    it('asks before going back to the kanban with the browser, and restores the address', async () => {
      const { user, router, note } = await renderWithNote()
      const candidaturePath = `${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`

      router.back()
      const dialog = within(await unsavedDialog())
      expect(window.location.pathname).toBe(KANBAN_PATH)
      await user.click(dialog.getByRole('button', { name: 'Reprendre la modification' }))

      await vi.waitFor(() => expect(window.location.pathname).toBe(candidaturePath))
      expect(router.currentRoute.value.path).toBe(candidaturePath)
      expect(note).toHaveValue('À rappeler')
    })

    it('returns to the note on Escape', async () => {
      const { user, router } = await renderWithNote()

      await user.click(closeButton())
      await unsavedDialog()
      await user.keyboard('{Escape}')

      await vi.waitFor(() => expect(screen.queryByRole('dialog', { name: 'Modifications non enregistrées' })).not.toBeInTheDocument())
      expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_ALICE)
    })

    it('asks before changing the stage', async () => {
      const { sent, reloaded } = watchEtapeChanges()
      const { user, router } = await renderWithNote()

      await user.click(screen.getByRole('button', { name: 'Changer d\'étape' }))
      await user.click(await screen.findByRole('radio', { name: 'Entretien' }))
      await user.click(screen.getByRole('button', { name: 'Valider' }))

      const dialog = within(await unsavedDialog())
      expect(sent).not.toHaveBeenCalled()
      await user.click(dialog.getByRole('button', { name: 'Quitter sans enregistrer' }))

      await vi.waitFor(() => expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_BRUNO))
      expect(sent).toHaveBeenCalledOnce()
      await reloaded()
    })

    it('keeps the note typed in the follow-up column through the notes tab', async () => {
      const { user, panel, note } = await renderWithNote()

      await user.click(within(panel).getByRole('tab', { name: 'Notes' }))
      await vi.waitFor(() => expect(note).not.toBeVisible())
      await user.click(within(panel).getByRole('tab', { name: 'Candidature' }))

      await vi.waitFor(() => expect(note).toBeVisible())
      expect(note).toHaveValue('À rappeler')
    })

    it('keeps the note across tabs without asking', async () => {
      const { user, panel, note } = await renderWithNote()

      await user.click(within(panel).getByRole('tab', { name: 'Messages' }))
      await user.click(await within(panel).findByRole('tab', { name: 'Documents' }))

      expect(await within(panel).findByRole('tab', { name: 'Documents', selected: true })).toBeInTheDocument()
      expect(screen.queryByRole('dialog', { name: 'Modifications non enregistrées' })).not.toBeInTheDocument()
      expect(note).toHaveValue('À rappeler')
    })
  })

  it('asks before leaving the notes tab while a note is being edited, and keeps it on demand', async () => {
    const user = setupUser()
    const { panel } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/notes`])

    await user.click(await within(panel).findByRole('button', { name: 'Actions sur la note de Marie Dupont' }))
    await user.click(await screen.findByRole('menuitem', { name: 'Modifier la note' }))
    const field = await within(panel).findByRole('textbox', { name: 'Modifier la note' })
    await user.type(field, ' et motivé')
    await user.click(within(panel).getByRole('tab', { name: 'Documents' }))
    const dialog = within(await screen.findByRole('dialog', { name: 'Modifications non enregistrées' }))
    await user.click(dialog.getByRole('button', { name: 'Reprendre la modification' }))

    await vi.waitFor(() => expect(screen.queryByRole('dialog', { name: 'Modifications non enregistrées' })).not.toBeInTheDocument())
    expect(field).toHaveValue('Profil solide et motivé')
  })

  it('reopens on the candidature tab when moving to the next candidature', async () => {
    const user = setupUser()
    const { router } = await renderPanel([`${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/messages/${CONVERSATION.uuid}`])
    const navigation = within(await screen.findByRole('navigation', { name: 'Navigation entre les candidatures de l\'étape' }))

    await user.click(navigation.getByRole('button', { name: 'Suivant' }))

    await vi.waitFor(() => expect(router.currentRoute.value.params.candidatureUuid).toBe(CANDIDATURE_BRUNO))
    expect(router.currentRoute.value.path).toBe(`${KANBAN_PATH}/candidatures/${CANDIDATURE_BRUNO}`)
    expect(router.currentRoute.value.meta.tab).toBe('candidature')
  })
})
