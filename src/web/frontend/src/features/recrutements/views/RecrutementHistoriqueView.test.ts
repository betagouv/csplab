import type { Activity } from '@/features/activities/types'
import { screen, within } from '@testing-library/vue'
import { delay } from 'msw'
import { describe, expect, it, vi } from 'vitest'
import { RouterView } from 'vue-router'
import { ACTIVITE, CANDIDATURE_ALICE, ORGANISME_UUID, RECRUTEMENT_DETAIL, RECRUTEMENT_UUID } from '@/test/fixtures/candidatures'
import { CONVERSATION_UUID } from '@/test/fixtures/messages'
import { motifsRefus, motifsRefusFailure } from '@/test/handlers/candidatures'
import { recrutementActivities, recrutementActivitiesByType, recrutementActivitiesFailure, recrutementDetail } from '@/test/handlers/recrutements'
import { renderWithApp, setupUser } from '@/test/render'
import { server } from '@/test/server'
import RecrutementHistoriqueView from './RecrutementHistoriqueView.vue'

const ETAPE_AJOUTEE = { ...ACTIVITE, event_name: 'EtapeAjoutee', object_type: 'recrutement', object_id: RECRUTEMENT_UUID, details: { name: 'Test technique' } } as const
const HISTORIQUE_ROUTE = `/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/historique`
const READABLE_RECRUTEMENT = { ...RECRUTEMENT_DETAIL, authorized_actions: ['list_recrutement_logs' as const] }

function deferredActivities() {
  let resolve: (activities: Activity[]) => void = () => {}
  const promise = new Promise<Activity[]>((settle) => {
    resolve = settle
  })
  return { promise, resolve }
}

const REFUS = { ...ACTIVITE, event_name: 'CandidatureEtapeModifiee', details: { name: 'Refus', rejection_reason: 'autre' } } as const
const LONGER_THAN_MINIMUM_SKELETON_MS = 500

describe('recrutementHistoriqueView', () => {
  it('shows the activity count and requests the next page of 50', async () => {
    const requested = vi.fn()
    server.use(recrutementActivities([ACTIVITE], 51, requested))
    const user = setupUser()
    await renderWithApp(RecrutementHistoriqueView, { props: { organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID } })

    expect(await screen.findByText('51 activités')).toBeInTheDocument()
    await user.click(screen.getByTitle('Page 2'))

    expect(requested).toHaveBeenNthCalledWith(1, '1', '50', [])
    await vi.waitFor(() => expect(requested).toHaveBeenLastCalledWith('2', '50', []))
  })

  it('keeps the current activities while the next page loads', async () => {
    const requested = vi.fn((page: string | null) => page === '2' ? delay('infinite') : undefined)
    server.use(recrutementActivities([ACTIVITE], 51, requested))
    const user = setupUser()
    await renderWithApp(RecrutementHistoriqueView, { props: { organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID } })
    expect(await screen.findByText('51 activités')).toBeInTheDocument()

    await user.click(screen.getByTitle('Page 2'))

    await vi.waitFor(() => expect(requested).toHaveBeenLastCalledWith('2', '50', []))
    expect(screen.getByText('51 activités')).toBeInTheDocument()
  })

  it('waits for the motifs de refus to show the activities and their count', async () => {
    server.use(motifsRefus(undefined, () => delay(LONGER_THAN_MINIMUM_SKELETON_MS)), recrutementActivities([REFUS], 1))
    await renderWithApp(RecrutementHistoriqueView, { props: { organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID } })

    expect(await screen.findByText('1 activité')).toBeInTheDocument()
    expect(screen.getByText(/pour le motif « Autre »/)).toBeInTheDocument()
  })

  it('reports a loading failure without waiting for the motifs de refus', async () => {
    server.use(motifsRefus(undefined, () => delay('infinite')), recrutementActivitiesFailure(500))
    await renderWithApp(RecrutementHistoriqueView, { props: { organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID } })

    expect(await screen.findByText('Les activités n\'ont pas pu être chargées.')).toBeInTheDocument()
  })

  it('lists the activities without their motif when the motifs de refus cannot be loaded', async () => {
    server.use(motifsRefusFailure(500), recrutementActivities([REFUS], 1))
    await renderWithApp(RecrutementHistoriqueView, { props: { organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID } })

    expect(await screen.findByText(/^a déplacé/)).toBeInTheDocument()
    expect(screen.queryByText(/pour le motif/)).not.toBeInTheDocument()
  })

  it('opens the conversation of a message in the panel of its candidature', async () => {
    const message = { ...ACTIVITE, event_name: 'MessageCree', details: { type: 'message', related_type: 'conversation', related_id: CONVERSATION_UUID } } as const
    server.use(recrutementActivities([message], 1))
    await renderWithApp(RecrutementHistoriqueView, { props: { organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID } })

    expect(await screen.findByRole('link', { name: 'message' })).toHaveAttribute(
      'href',
      `/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/candidatures/${CANDIDATURE_ALICE}/messages/${CONVERSATION_UUID}`,
    )
  })

  it('links an etape to the process for a user who can change it', async () => {
    server.use(recrutementActivities([ETAPE_AJOUTEE]), recrutementDetail({ ...RECRUTEMENT_DETAIL, authorized_actions: ['update_recrutement_etapes'] }))
    await renderWithApp(RecrutementHistoriqueView, { props: { organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID } })

    expect(await screen.findByRole('link', { name: 'Test technique' }))
      .toHaveAttribute('href', `/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/etapes-recrutement`)
  })

  it('names an etape without a link for a user who cannot change the process', async () => {
    server.use(recrutementActivities([ETAPE_AJOUTEE]), recrutementDetail({ ...RECRUTEMENT_DETAIL, authorized_actions: [] }))
    await renderWithApp(RecrutementHistoriqueView, { props: { organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID } })

    expect(await screen.findByText('Test technique')).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Test technique' })).not.toBeInTheDocument()
  })

  it('filters the activities by event types and goes back to the first page', async () => {
    const requested = vi.fn()
    server.use(recrutementDetail(READABLE_RECRUTEMENT), recrutementActivities([ACTIVITE], 51, requested))
    const user = setupUser()
    const { router } = await renderWithApp(RouterView, { route: HISTORIQUE_ROUTE })
    await user.click(await screen.findByTitle('Page 2'))
    await vi.waitFor(() => expect(requested).toHaveBeenLastCalledWith('2', '50', []))

    await user.click(screen.getByRole('button', { name: 'Filtres' }))
    const drawer = await screen.findByRole('dialog', { name: 'Filtres' })
    await user.click(within(drawer).getByRole('checkbox', { name: 'Étiquettes' }))
    await user.click(within(drawer).getByRole('checkbox', { name: 'Messages' }))
    await user.click(within(drawer).getByRole('button', { name: 'Appliquer les filtres' }))

    await vi.waitFor(() => expect(requested).toHaveBeenLastCalledWith('1', '50', ['messages', 'tags']))
    expect(requested).toHaveBeenCalledTimes(3)
    expect(router.currentRoute.value.query).toEqual({ event_type: ['messages', 'tags'] })
  })

  it('stays on the page when the filters are applied unchanged', async () => {
    const requested = vi.fn()
    server.use(recrutementDetail(READABLE_RECRUTEMENT), recrutementActivities([ACTIVITE], 51, requested))
    const user = setupUser()
    const { router } = await renderWithApp(RouterView, { route: `${HISTORIQUE_ROUTE}?event_type=messages&page=2` })

    await user.click(await screen.findByRole('button', { name: 'Filtres (1)' }))
    const drawer = await screen.findByRole('dialog', { name: 'Filtres' })
    await user.click(within(drawer).getByRole('button', { name: 'Appliquer les filtres' }))

    await vi.waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(router.currentRoute.value.query).toEqual({ event_type: 'messages', page: '2' })
    expect(requested).toHaveBeenCalledExactlyOnceWith('2', '50', ['messages'])
  })

  it('goes back to the page and the filters it was left with', async () => {
    const requested = vi.fn()
    server.use(recrutementDetail(READABLE_RECRUTEMENT), recrutementActivities([ACTIVITE], 51, requested))
    const user = setupUser()
    const { router } = await renderWithApp(RouterView, { route: `${HISTORIQUE_ROUTE}?event_type=messages` })
    await user.click(await screen.findByTitle('Page 2'))
    await vi.waitFor(() => expect(router.currentRoute.value.query).toEqual({ event_type: 'messages', page: '2' }))

    await router.push('/')
    router.back()

    expect(await screen.findByTitle('Page 2')).toHaveAttribute('aria-current', 'page')
    expect(screen.getByRole('button', { name: 'Filtres (1)' })).toBeInTheDocument()
    await vi.waitFor(() => expect(requested).toHaveBeenCalledTimes(3))
    expect(requested.mock.calls.map(([page]) => page)).toEqual(['1', '2', '2'])
  })

  it.each(['-1', 'deux'])('opens the first page when the address asks for page %s', async (page) => {
    const requested = vi.fn()
    server.use(recrutementDetail(READABLE_RECRUTEMENT), recrutementActivities([ACTIVITE], 51, requested))
    await renderWithApp(RouterView, { route: `${HISTORIQUE_ROUTE}?page=${page}` })

    expect(await screen.findByTitle('Page 1')).toHaveAttribute('aria-current', 'page')
    expect(requested).toHaveBeenCalledExactlyOnceWith('1', '50', [])
  })

  it('waits for the filtered activities before counting them', async () => {
    const filteredActivities = deferredActivities()
    server.use(
      recrutementDetail(READABLE_RECRUTEMENT),
      recrutementActivitiesByType(eventTypes => eventTypes.length > 0 ? filteredActivities.promise : [ACTIVITE]),
    )
    const user = setupUser()
    await renderWithApp(RouterView, { route: HISTORIQUE_ROUTE })
    expect(await screen.findByText('1 activité')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Filtres' }))
    const drawer = await screen.findByRole('dialog', { name: 'Filtres' })
    await user.click(within(drawer).getByRole('checkbox', { name: 'Messages' }))
    await user.click(within(drawer).getByRole('button', { name: 'Appliquer les filtres' }))

    expect(await screen.findByRole('button', { name: 'Filtres (1)' })).toBeInTheDocument()
    expect(screen.queryByText('1 activité')).not.toBeInTheDocument()
    filteredActivities.resolve([ACTIVITE, { ...ACTIVITE, event_name: 'MessageCree' }])
    expect(await screen.findByText('2 activités')).toBeInTheDocument()
  })

  it('resets the filters of the address when no activity matches', async () => {
    const allActivities = deferredActivities()
    server.use(
      recrutementDetail(READABLE_RECRUTEMENT),
      recrutementActivitiesByType(eventTypes => eventTypes.length > 0 ? [] : allActivities.promise),
    )
    const user = setupUser()
    const { router } = await renderWithApp(RouterView, { route: `${HISTORIQUE_ROUTE}?event_type=messages` })
    expect(await screen.findByText('Aucune activité ne correspond aux filtres.')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Réinitialiser les filtres' }))

    expect(await screen.findByRole('button', { name: 'Filtres' })).toHaveFocus()
    expect(screen.queryByText('Aucune activité sur ce recrutement.')).not.toBeInTheDocument()
    expect(router.currentRoute.value.query).toEqual({})
    allActivities.resolve([ACTIVITE])
    expect(await screen.findByText('1 activité')).toBeInTheDocument()
  })

  it('resets the filters from the drawer', async () => {
    server.use(recrutementDetail(READABLE_RECRUTEMENT), recrutementActivities([ACTIVITE]))
    const user = setupUser()
    const { router } = await renderWithApp(RouterView, { route: `${HISTORIQUE_ROUTE}?event_type=messages` })

    await user.click(await screen.findByRole('button', { name: 'Filtres (1)' }))
    const drawer = await screen.findByRole('dialog', { name: 'Filtres' })
    await user.click(within(drawer).getByRole('button', { name: 'Réinitialiser' }))

    await vi.waitFor(() => expect(router.currentRoute.value.query).toEqual({}))
    expect(within(drawer).getByRole('checkbox', { name: 'Messages' })).not.toBeChecked()
  })

  it('gives no count when the filtered activities fail to load', async () => {
    server.use(recrutementDetail(READABLE_RECRUTEMENT), recrutementActivitiesFailure(500))
    await renderWithApp(RouterView, { route: `${HISTORIQUE_ROUTE}?event_type=messages` })

    expect(await screen.findByText('Les activités n\'ont pas pu être chargées.')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Filtres (1)' })).toBeInTheDocument()
    expect(screen.queryByText(/\d+ activité/)).not.toBeInTheDocument()
  })
})
