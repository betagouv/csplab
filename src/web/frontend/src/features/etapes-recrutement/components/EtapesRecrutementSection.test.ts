import type { UpdateEtapeRecrutement } from '../types'
import type { EtapeFixture } from '@/test/fixtures/etapes-recrutement'
import { screen, within } from '@testing-library/vue'
import { describe, expect, it, vi } from 'vitest'
import { ORGANISME_UUID, RECRUTEMENT_UUID } from '@/test/fixtures/candidatures'
import { ENTRETIEN, ETAPES, ETAPES_RENAMED, PRESELECTION, RECEPTION, RECRUTEMENT, REFUS } from '@/test/fixtures/etapes-recrutement'
import {
  etapesOffre,
  etapesOffreInit,
  etapesOffreInitFailure,
  etapesOffreUpdate,
  etapesOffreUpdateFailure,
} from '@/test/handlers/etapes-recrutement'
import { renderWithApp, setupUser, withToaster } from '@/test/render'
import { server } from '@/test/server'
import { ETAPES_TEXTS_OFFRE } from '../constants/etape-recrutement'
import EtapesRecrutementSection from './EtapesRecrutementSection.vue'

const Host = withToaster(EtapesRecrutementSection, {
  params: { type: 'offre', organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID },
  texts: ETAPES_TEXTS_OFFRE,
})

const NOUVELLE: EtapeFixture = { uuid: 'ffffffff-0001-0001-0001-000000000006', nom: 'Test technique', categorie: 'EN_COURS' }
const NOUVELLE_SAISIE: UpdateEtapeRecrutement = { nom: 'Test technique', categorie: 'EN_COURS' }

const REFUSAL_REASON = 'L\'étape Entretien ne peut être supprimée car 3 candidatures sont en cours'
const NAME_TAKEN_MESSAGE = 'Une étape portant ce nom existe déjà dans le processus.'
const DUPLICATE_REASON = 'Chaque couple (nom, catégorie) doit être unique'
const SEQUENCE_REASON = 'Configuration des étapes invalide : Seules les étapes EN_COURS peuvent être placées entre ENTREE et REFUS'

function updateSpy() {
  return vi.fn<(organismeUuid: string, recrutementUuid: string, payload: UpdateEtapeRecrutement[]) => void>()
}

function displayedNoms() {
  return screen.getAllByText(/^(Réception|Présélection|Entretien|Test technique|Refus|Recrutement)$/).map(element => element.textContent)
}

async function openSection() {
  const user = setupUser()
  await renderWithApp(Host)
  await screen.findByRole('button', { name: `Actions pour ${RECEPTION.nom}` })
  return user
}

async function chooseAction(user: ReturnType<typeof setupUser>, etape: EtapeFixture, action: string) {
  await user.click(screen.getByRole('button', { name: `Actions pour ${etape.nom}` }))
  await user.click(await screen.findByRole('menuitem', { name: action }))
}

async function submitName(user: ReturnType<typeof setupUser>, nom: string, confirm: string) {
  const dialog = await screen.findByRole('dialog')
  const input = within(dialog).getByRole('textbox', { name: 'Nom de l\'étape' })
  await user.clear(input)
  await user.type(input, nom)
  await user.click(within(dialog).getByRole('button', { name: confirm }))
}

async function confirmDeletion(user: ReturnType<typeof setupUser>, etape: EtapeFixture) {
  await chooseAction(user, etape, 'Supprimer')
  const dialog = await screen.findByRole('dialog', { name: 'Supprimer l\'étape' })
  expect(dialog).toHaveAccessibleDescription(`Voulez-vous vraiment supprimer l'étape «\u00A0${etape.nom}\u00A0»\u00A0? Cette action est irréversible.`)
  await user.click(within(dialog).getByRole('button', { name: 'Supprimer' }))
}

async function confirmReset(user: ReturnType<typeof setupUser>) {
  await user.click(screen.getByRole('button', { name: 'Réinitialiser' }))
  const dialog = await screen.findByRole('dialog', { name: 'Réinitialiser les étapes' })
  expect(dialog).toHaveAccessibleDescription(ETAPES_TEXTS_OFFRE.resetDescription)
  await user.click(within(dialog).getByRole('button', { name: 'Réinitialiser' }))
}

describe('etapesRecrutementSection', () => {
  it('adds a new étape before the final étapes, with the spaces around its name removed, and closes the dialog', async () => {
    const sent = updateSpy()
    server.use(etapesOffreUpdate([RECEPTION, PRESELECTION, ENTRETIEN, NOUVELLE, REFUS, RECRUTEMENT], sent))
    const user = await openSection()

    await user.click(screen.getByRole('button', { name: 'Ajouter une étape' }))
    await submitName(user, ' Test technique ', 'Ajouter')

    expect(await screen.findByRole('button', { name: `Actions pour ${NOUVELLE.nom}` })).toBeInTheDocument()
    expect(sent).toHaveBeenCalledWith(ORGANISME_UUID, RECRUTEMENT_UUID, [RECEPTION, PRESELECTION, ENTRETIEN, NOUVELLE_SAISIE, REFUS, RECRUTEMENT])
    await vi.waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
  })

  it('adds a new étape at the end when no final étape exists', async () => {
    const sent = updateSpy()
    server.use(etapesOffre([RECEPTION, PRESELECTION]), etapesOffreUpdate([RECEPTION, PRESELECTION, NOUVELLE], sent))
    const user = await openSection()

    await user.click(screen.getByRole('button', { name: 'Ajouter une étape' }))
    await submitName(user, 'Test technique', 'Ajouter')

    await vi.waitFor(() => expect(sent).toHaveBeenCalledWith(ORGANISME_UUID, RECRUTEMENT_UUID, [RECEPTION, PRESELECTION, NOUVELLE_SAISIE]))
  })

  it.each([
    { action: 'Ajouter une étape au-dessus', expected: [RECEPTION, NOUVELLE_SAISIE, PRESELECTION, ENTRETIEN, REFUS, RECRUTEMENT] },
    { action: 'Ajouter une étape en dessous', expected: [RECEPTION, PRESELECTION, NOUVELLE_SAISIE, ENTRETIEN, REFUS, RECRUTEMENT] },
  ])('adds a new étape from the menu entry $action', async ({ action, expected }) => {
    const sent = updateSpy()
    server.use(etapesOffreUpdate(ETAPES, sent))
    const user = await openSection()

    await chooseAction(user, PRESELECTION, action)
    await submitName(user, 'Test technique', 'Ajouter')

    await vi.waitFor(() => expect(sent).toHaveBeenCalledWith(ORGANISME_UUID, RECRUTEMENT_UUID, expected))
  })

  it('keeps the dialog open with the typed name when the addition fails', async () => {
    server.use(etapesOffreUpdateFailure(500))
    const user = await openSection()

    await user.click(screen.getByRole('button', { name: 'Ajouter une étape' }))
    await submitName(user, 'Test technique', 'Ajouter')

    expect(await screen.findByRole('heading', { name: 'L\'ajout de l\'étape a échoué', hidden: true })).toBeInTheDocument()
    const dialog = screen.getByRole('dialog', { name: 'Ajouter une étape' })
    expect(within(dialog).getByRole('textbox', { name: 'Nom de l\'étape' })).toHaveValue('Test technique')
    expect(displayedNoms()).toEqual(ETAPES.map(({ nom }) => nom))
  })

  it('renames an étape', async () => {
    const sent = updateSpy()
    server.use(etapesOffreUpdate(ETAPES_RENAMED, sent))
    const user = await openSection()

    await chooseAction(user, PRESELECTION, 'Renommer')
    expect(screen.getByRole('textbox', { name: 'Nom de l\'étape' })).toHaveValue(PRESELECTION.nom)
    await submitName(user, 'Présélection RH', 'Renommer')

    expect(await screen.findByRole('button', { name: 'Actions pour Présélection RH' })).toBeInTheDocument()
    expect(sent).toHaveBeenCalledWith(ORGANISME_UUID, RECRUTEMENT_UUID, ETAPES_RENAMED)
  })

  it('keeps the dialog open with the typed name when renaming fails', async () => {
    server.use(etapesOffreUpdateFailure(500))
    const user = await openSection()

    await chooseAction(user, ENTRETIEN, 'Renommer')
    await submitName(user, 'Entretien RH', 'Renommer')

    expect(await screen.findByRole('heading', { name: 'Le renommage de l\'étape a échoué', hidden: true })).toBeInTheDocument()
    const dialog = screen.getByRole('dialog', { name: 'Renommer l\'étape' })
    expect(within(dialog).getByRole('textbox', { name: 'Nom de l\'étape' })).toHaveValue('Entretien RH')
  })

  it('refuses a name already used by an étape of another catégorie, under the field, without sending anything', async () => {
    const sent = updateSpy()
    server.use(etapesOffreUpdate(ETAPES, sent))
    const user = await openSection()

    await user.click(screen.getByRole('button', { name: 'Ajouter une étape' }))
    await submitName(user, ` ${REFUS.nom} `, 'Ajouter')

    const dialog = screen.getByRole('dialog', { name: 'Ajouter une étape' })
    const input = within(dialog).getByRole('textbox', { name: 'Nom de l\'étape' })
    expect(input).toHaveAccessibleDescription(NAME_TAKEN_MESSAGE)
    expect(input).toBeInvalid()
    expect(input).toHaveValue(` ${REFUS.nom} `)
    expect(screen.queryByRole('heading', { name: 'L\'ajout de l\'étape a échoué', hidden: true })).not.toBeInTheDocument()
    expect(sent).not.toHaveBeenCalled()
  })

  it('refuses renaming an étape with the name of another étape', async () => {
    const sent = updateSpy()
    server.use(etapesOffreUpdate(ETAPES, sent))
    const user = await openSection()

    await chooseAction(user, PRESELECTION, 'Renommer')
    await submitName(user, ENTRETIEN.nom, 'Renommer')

    const dialog = screen.getByRole('dialog', { name: 'Renommer l\'étape' })
    expect(within(dialog).getByRole('textbox', { name: 'Nom de l\'étape' })).toHaveAccessibleDescription(NAME_TAKEN_MESSAGE)
    expect(sent).not.toHaveBeenCalled()
  })

  it('accepts renaming an étape with its own name', async () => {
    const sent = updateSpy()
    server.use(etapesOffreUpdate(ETAPES, sent))
    const user = await openSection()

    await chooseAction(user, PRESELECTION, 'Renommer')
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Renommer' }))

    await vi.waitFor(() => expect(sent).toHaveBeenCalledWith(ORGANISME_UUID, RECRUTEMENT_UUID, ETAPES))
    await vi.waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(screen.queryByText(NAME_TAKEN_MESSAGE)).not.toBeInTheDocument()
  })

  it('accepts renaming an étape with its own name when an étape of another catégorie has the same name', async () => {
    const namesakes = ETAPES.map(etape => etape === REFUS ? { ...etape, nom: ENTRETIEN.nom } : etape)
    const sent = updateSpy()
    server.use(etapesOffre(namesakes), etapesOffreUpdate(namesakes, sent))
    const user = await openSection()

    await user.click(screen.getAllByRole('button', { name: `Actions pour ${ENTRETIEN.nom}` })[0]!)
    await user.click(await screen.findByRole('menuitem', { name: 'Renommer' }))
    await user.click(within(await screen.findByRole('dialog')).getByRole('button', { name: 'Renommer' }))

    await vi.waitFor(() => expect(sent).toHaveBeenCalledWith(ORGANISME_UUID, RECRUTEMENT_UUID, namesakes))
    await vi.waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(screen.queryByText(NAME_TAKEN_MESSAGE)).not.toBeInTheDocument()
  })

  it('removes the error as soon as the typed name changes', async () => {
    const user = await openSection()

    await user.click(screen.getByRole('button', { name: 'Ajouter une étape' }))
    await submitName(user, ENTRETIEN.nom, 'Ajouter')
    const input = within(screen.getByRole('dialog')).getByRole('textbox', { name: 'Nom de l\'étape' })
    expect(input).toHaveAccessibleDescription(NAME_TAKEN_MESSAGE)

    await user.type(input, ' final')

    expect(input).not.toHaveAccessibleDescription(NAME_TAKEN_MESSAGE)
    expect(input).toBeValid()
  })

  it.each([
    { form: 'with its prefix', reason: `Configuration des étapes invalide : ${DUPLICATE_REASON}` },
    { form: 'without prefix', reason: DUPLICATE_REASON },
  ])('shows the same error under the field when the server refuses the name, reason $form', async ({ reason }) => {
    server.use(etapesOffreUpdateFailure(400, { error: reason }))
    const user = await openSection()

    await user.click(screen.getByRole('button', { name: 'Ajouter une étape' }))
    await submitName(user, 'Test technique', 'Ajouter')

    const dialog = screen.getByRole('dialog', { name: 'Ajouter une étape' })
    const input = within(dialog).getByRole('textbox', { name: 'Nom de l\'étape' })
    await vi.waitFor(() => expect(input).toHaveAccessibleDescription(NAME_TAKEN_MESSAGE))
    expect(input).toHaveValue('Test technique')
    expect(screen.queryByText(reason)).not.toBeInTheDocument()
    expect(screen.queryByRole('heading', { name: 'L\'ajout de l\'étape a échoué', hidden: true })).not.toBeInTheDocument()
  })

  it('keeps the message with the server reason and a valid field when the addition is refused for another reason', async () => {
    server.use(etapesOffreUpdateFailure(400, { error: SEQUENCE_REASON }))
    const user = await openSection()

    await user.click(screen.getByRole('button', { name: 'Ajouter une étape' }))
    await submitName(user, 'Test technique', 'Ajouter')

    expect(await screen.findByText(SEQUENCE_REASON)).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'L\'ajout de l\'étape a échoué', hidden: true })).toBeInTheDocument()
    const input = within(screen.getByRole('dialog', { name: 'Ajouter une étape' })).getByRole('textbox', { name: 'Nom de l\'étape' })
    expect(input).toHaveValue('Test technique')
    expect(input).toBeValid()
  })

  it('deletes an étape once confirmed and shows the étapes the server answers', async () => {
    const sent = updateSpy()
    server.use(etapesOffreUpdate([RECEPTION, PRESELECTION, REFUS, RECRUTEMENT], sent))
    const user = await openSection()

    await confirmDeletion(user, ENTRETIEN)

    await vi.waitFor(() => expect(displayedNoms()).toEqual([RECEPTION.nom, PRESELECTION.nom, REFUS.nom, RECRUTEMENT.nom]))
    expect(sent).toHaveBeenCalledWith(ORGANISME_UUID, RECRUTEMENT_UUID, [RECEPTION, PRESELECTION, REFUS, RECRUTEMENT])
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })

  it('keeps the dialog open with the server reason when the deletion is refused', async () => {
    server.use(etapesOffreUpdateFailure(400, { error: REFUSAL_REASON }))
    const user = await openSection()

    await confirmDeletion(user, ENTRETIEN)

    expect(await screen.findByText(REFUSAL_REASON)).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'La suppression de l\'étape a échoué', hidden: true })).toBeInTheDocument()
    expect(screen.getByRole('dialog', { name: 'Supprimer l\'étape' })).toBeInTheDocument()
    expect(displayedNoms()).toEqual(ETAPES.map(({ nom }) => nom))
  })

  it('moves an étape down by saving the new order', async () => {
    const sent = updateSpy()
    server.use(etapesOffreUpdate([RECEPTION, ENTRETIEN, PRESELECTION, REFUS, RECRUTEMENT], sent))
    const user = await openSection()

    await chooseAction(user, PRESELECTION, 'Descendre')

    await vi.waitFor(() => expect(displayedNoms()).toEqual([RECEPTION.nom, ENTRETIEN.nom, PRESELECTION.nom, REFUS.nom, RECRUTEMENT.nom]))
    expect(sent).toHaveBeenCalledWith(ORGANISME_UUID, RECRUTEMENT_UUID, [RECEPTION, ENTRETIEN, PRESELECTION, REFUS, RECRUTEMENT])
  })

  it('keeps the server order with a message when moving an étape fails', async () => {
    server.use(etapesOffreUpdateFailure(500))
    const user = await openSection()

    await chooseAction(user, ENTRETIEN, 'Monter')

    expect(await screen.findByRole('heading', { name: 'Le déplacement de l\'étape a échoué' })).toBeInTheDocument()
    expect(displayedNoms()).toEqual(ETAPES.map(({ nom }) => nom))
  })

  it.each([
    { etape: RECEPTION, actions: ['Renommer', 'Ajouter une étape en dessous'] },
    { etape: REFUS, actions: ['Renommer', 'Ajouter une étape au-dessus'] },
    { etape: RECRUTEMENT, actions: ['Renommer'] },
  ])('offers only the actions allowed on the étape $etape.nom', async ({ etape, actions }) => {
    const user = await openSection()

    await user.click(screen.getByRole('button', { name: `Actions pour ${etape.nom}` }))

    const items = await screen.findAllByRole('menuitem')
    expect(items.map(item => item.textContent.trim())).toEqual(actions)
  })

  it('follows the actions the server allows rather than the catégorie of the étape', async () => {
    server.use(etapesOffre(ETAPES.map(etape => etape === ENTRETIEN ? { ...etape, etape_actions: ['rename_etape', 'insert_etape_after'] } : etape)))
    const user = await openSection()

    await user.click(screen.getByRole('button', { name: `Actions pour ${ENTRETIEN.nom}` }))

    const items = await screen.findAllByRole('menuitem')
    expect(items.map(item => item.textContent.trim())).toEqual(['Renommer', 'Ajouter une étape en dessous'])
  })

  it('offers no action when the server allows none', async () => {
    server.use(etapesOffre(ETAPES.map(etape => ({ ...etape, etape_actions: [] }))))
    await renderWithApp(Host)

    expect(await screen.findByText(RECEPTION.nom)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Actions pour/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Ajouter une étape' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Réinitialiser' })).not.toBeInTheDocument()
  })

  it('allows adding above or below, moving up and deleting the last étape in progress, and disables moving it down', async () => {
    const user = await openSection()

    await user.click(screen.getByRole('button', { name: `Actions pour ${ENTRETIEN.nom}` }))

    await screen.findByRole('menuitem', { name: 'Renommer' })
    for (const action of ['Ajouter une étape au-dessus', 'Ajouter une étape en dessous', 'Monter', 'Supprimer']) {
      expect(screen.getByRole('menuitem', { name: action })).not.toHaveAttribute('aria-disabled', 'true')
    }
    expect(screen.getByRole('menuitem', { name: 'Descendre' })).toHaveAttribute('aria-disabled', 'true')
  })

  it('resets the étapes once confirmed and closes the dialog', async () => {
    server.use(etapesOffre(ETAPES_RENAMED), etapesOffreInit(ETAPES))
    const user = await openSection()

    await confirmReset(user)

    expect(await screen.findByRole('button', { name: `Actions pour ${PRESELECTION.nom}` })).toBeInTheDocument()
    await vi.waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
  })

  it('keeps the dialog open when the reset fails', async () => {
    server.use(etapesOffreInitFailure(500))
    const user = await openSection()

    await confirmReset(user)

    expect(await screen.findByRole('heading', { name: 'La réinitialisation des étapes a échoué', hidden: true })).toBeInTheDocument()
    expect(screen.getByRole('dialog', { name: 'Réinitialiser les étapes' })).toBeInTheDocument()
    expect(displayedNoms()).toEqual(ETAPES.map(({ nom }) => nom))
  })
})
