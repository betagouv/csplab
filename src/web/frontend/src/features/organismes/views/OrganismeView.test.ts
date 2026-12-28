import { screen, within } from '@testing-library/vue'
import { delay } from 'msw'
import { describe, expect, it, vi } from 'vitest'
import { RouterView } from 'vue-router'
import { getMe } from '@/api/utilisateur'
import { ACTIVITE, RECRUTEMENT_UUID, USER_ORGANISME } from '@/test/fixtures/candidatures'
import { ETAPES, RECEPTION } from '@/test/fixtures/etapes-recrutement'
import { ORGANISME_DETAIL } from '@/test/fixtures/organismes'
import { makeUser, STAFF_ACTIONS } from '@/test/fixtures/utilisateur'
import { etapesOrganisme } from '@/test/handlers/etapes-recrutement'
import { organismeActivities, organismeDetail, organismeDetailFailure } from '@/test/handlers/organismes'
import { renderWithApp, setupUser } from '@/test/render'
import { server } from '@/test/server'

const ORGANISME_ROUTE = `/organismes/${ORGANISME_DETAIL.uuid}`

describe('organismeView', () => {
  it('names the organisme of the address in the page header', async () => {
    const requested = vi.fn()
    server.use(organismeDetail(ORGANISME_DETAIL, requested))
    await renderWithApp(RouterView, { route: ORGANISME_ROUTE })

    expect(await screen.findByText(ORGANISME_DETAIL.nom)).toBeInTheDocument()
    expect(requested).toHaveBeenCalledWith(ORGANISME_DETAIL.uuid)
  })

  it('opens the stages tab of the organisme from its address', async () => {
    const requested = vi.fn()
    server.use(etapesOrganisme(ETAPES, requested))
    await renderWithApp(RouterView, { route: `${ORGANISME_ROUTE}/etapes` })

    expect(await screen.findByRole('tab', { name: /Étapes de recrutement/, selected: true })).toBeInTheDocument()
    expect(await screen.findByRole('heading', { name: 'Étapes de recrutement' })).toBeInTheDocument()
    expect(await screen.findByRole('button', { name: `Actions pour ${RECEPTION.nom}` })).toBeInTheDocument()
    expect(requested).toHaveBeenCalledWith(ORGANISME_DETAIL.uuid)
  })

  it('shows the not found page when the organisme does not exist', async () => {
    server.use(organismeDetailFailure(404))
    await renderWithApp(RouterView, { route: ORGANISME_ROUTE })

    expect(await screen.findByText('Cette page n’existe pas.')).toBeInTheDocument()
  })

  it('opens the activity history to a member who can read it', async () => {
    vi.mocked(getMe).mockResolvedValue(makeUser([{ ...USER_ORGANISME, uuid: ORGANISME_DETAIL.uuid, authorized_actions: ['list_organisme_logs'] }]))
    server.use(organismeActivities([{ ...ACTIVITE, event_name: 'OrganismeCree' }]))
    await renderWithApp(RouterView, { route: `${ORGANISME_ROUTE}/historique` })

    expect(await screen.findByRole('tab', { name: /Historique d'activité/, selected: true })).toBeInTheDocument()
    expect(await within(screen.getByRole('tabpanel')).findByRole('listitem')).toHaveTextContent('Marie Dupont a créé l\'organisme')
  })

  it('shows the latest activities when the history tab is opened again', async () => {
    vi.mocked(getMe).mockResolvedValue(makeUser([{ ...USER_ORGANISME, uuid: ORGANISME_DETAIL.uuid, authorized_actions: ['list_organisme_logs'] }]))
    server.use(organismeActivities([ACTIVITE]))
    const { router } = await renderWithApp(RouterView, { route: `${ORGANISME_ROUTE}/historique` })
    expect(await screen.findByText('1 activité')).toBeInTheDocument()

    await router.push(`${ORGANISME_ROUTE}/etapes`)
    server.use(organismeActivities([{ ...ACTIVITE, event_name: 'TagCree' }, ACTIVITE]))
    await router.push(`${ORGANISME_ROUTE}/historique`)

    expect(await screen.findByText('2 activités')).toBeInTheDocument()
  })

  it('keeps the activity history open to an admin whose rights could not be loaded', async () => {
    vi.mocked(getMe).mockResolvedValue(makeUser([], STAFF_ACTIONS))
    server.use(organismeDetailFailure(500), etapesOrganisme(ETAPES), organismeActivities([ACTIVITE]))
    const { router } = await renderWithApp(RouterView, { route: `${ORGANISME_ROUTE}/etapes` })
    await screen.findByRole('button', { name: `Actions pour ${RECEPTION.nom}` })

    await router.push(`${ORGANISME_ROUTE}/historique`)

    expect(await screen.findByText('1 activité')).toBeInTheDocument()
  })

  it('links an étape of a recrutement to the étapes of that recrutement', async () => {
    vi.mocked(getMe).mockResolvedValue(makeUser([{ ...USER_ORGANISME, uuid: ORGANISME_DETAIL.uuid, authorized_actions: ['list_organisme_logs'] }]))
    server.use(organismeActivities([{ ...ACTIVITE, event_name: 'EtapeAjoutee', object_type: 'recrutement', object_id: RECRUTEMENT_UUID, details: { type: 'etape', name: RECEPTION.nom } }]))
    await renderWithApp(RouterView, { route: `${ORGANISME_ROUTE}/historique` })

    expect(await screen.findByRole('link', { name: RECEPTION.nom })).toHaveAttribute('href', `${ORGANISME_ROUTE}/recrutements/${RECRUTEMENT_UUID}/etapes-recrutement`)
  })

  it('filters the activity history by the event types of an organisme', async () => {
    const requested = vi.fn()
    vi.mocked(getMe).mockResolvedValue(makeUser([{ ...USER_ORGANISME, uuid: ORGANISME_DETAIL.uuid, authorized_actions: ['list_organisme_logs'] }]))
    server.use(organismeActivities([{ ...ACTIVITE, event_name: 'TagCree' }], requested))
    const user = setupUser()
    await renderWithApp(RouterView, { route: `${ORGANISME_ROUTE}/historique?event_type=messages&event_type=tags` })

    await user.click(await screen.findByRole('button', { name: 'Filtres (1)' }))
    const choices = within(await screen.findByRole('dialog', { name: 'Filtres' })).getAllByRole('checkbox')

    expect(choices.map(choice => choice.getAttribute('aria-checked'))).toEqual(['true', 'false', 'false'])
    expect(requested.mock.calls).toEqual([[['tags']]])
  })

  it('waits for the filtered activities of an organisme before counting them', async () => {
    vi.mocked(getMe).mockResolvedValue(makeUser([{ ...USER_ORGANISME, uuid: ORGANISME_DETAIL.uuid, authorized_actions: ['list_organisme_logs'] }]))
    server.use(organismeActivities([{ ...ACTIVITE, event_name: 'TagCree' }], eventTypes => eventTypes.length > 0 ? delay('infinite') : undefined))
    const user = setupUser()
    await renderWithApp(RouterView, { route: `${ORGANISME_ROUTE}/historique` })
    expect(await screen.findByText('1 activité')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Filtres' }))
    const drawer = await screen.findByRole('dialog', { name: 'Filtres' })
    await user.click(within(drawer).getByRole('checkbox', { name: 'Étiquettes' }))
    await user.click(within(drawer).getByRole('button', { name: 'Appliquer les filtres' }))

    expect(await screen.findByRole('button', { name: 'Filtres (1)' })).toBeInTheDocument()
    expect(screen.queryByText('1 activité')).not.toBeInTheDocument()
  })

  it('refuses the activity history to a member who cannot read it', async () => {
    vi.mocked(getMe).mockResolvedValue(makeUser([{ ...USER_ORGANISME, uuid: ORGANISME_DETAIL.uuid }]))
    server.use(organismeDetailFailure(404))
    const { router } = await renderWithApp(RouterView, { route: ORGANISME_ROUTE })
    await screen.findByText('Cette page n’existe pas.')

    await router.push(`${ORGANISME_ROUTE}/historique`)

    expect(await screen.findByText('Vous n’avez pas accès à cette page.')).toBeInTheDocument()
    expect(screen.queryByRole('tab', { name: /Historique d'activité/ })).not.toBeInTheDocument()
  })
})
