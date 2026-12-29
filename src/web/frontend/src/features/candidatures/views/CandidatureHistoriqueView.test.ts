import type { ActivityEventName } from '@/features/activities/types'
import { screen, within } from '@testing-library/vue'
import { delay } from 'msw'
import { describe, expect, it, vi } from 'vitest'
import { ACTIVITE, CANDIDATURE_ALICE, CANDIDATURE_PARAMS, KANBAN_PATH } from '@/test/fixtures/candidatures'
import { candidatureActivites, candidatureActivitesFailure, motifsRefus } from '@/test/handlers/candidatures'
import { renderWithApp } from '@/test/render'
import { server } from '@/test/server'
import CandidatureHistoriqueView from './CandidatureHistoriqueView.vue'

const LONGER_THAN_MINIMUM_SKELETON_MS = 500

describe('candidatureHistoriqueView', () => {
  it('lists every activity of the candidature with their count', async () => {
    const requested = vi.fn()
    const eventNames: ActivityEventName[] = ['NoteAjoutee', 'CandidatureEtapeModifiee', 'NoteEditee', 'NoteSupprimee']
    const results = eventNames.map(event_name => ({ ...ACTIVITE, event_name }))
    server.use(candidatureActivites(results, requested))
    await renderWithApp(CandidatureHistoriqueView, { props: { candidature: CANDIDATURE_PARAMS } })

    expect(await screen.findByRole('heading', { name: '4 activités récentes' })).toBeInTheDocument()
    expect(within(screen.getByRole('list')).getAllByRole('listitem')).toHaveLength(4)
    expect(requested).toHaveBeenCalledWith(CANDIDATURE_ALICE, null)
  })

  it('waits for the motifs de refus to show the activities and their count', async () => {
    server.use(motifsRefus(undefined, () => delay(LONGER_THAN_MINIMUM_SKELETON_MS)), candidatureActivites([{ ...ACTIVITE, event_name: 'CandidatureEtapeModifiee', details: { name: 'Refus', rejection_reason: 'experience_insuffisante' } }]))
    await renderWithApp(CandidatureHistoriqueView, { props: { candidature: CANDIDATURE_PARAMS } })

    expect(await screen.findByRole('heading', { name: '1 activité récente' })).toBeInTheDocument()
    expect(screen.getByRole('listitem')).toHaveTextContent('vers Refus pour le motif « Expérience insuffisante »')
  })

  it('reports a loading failure without waiting for the motifs de refus', async () => {
    server.use(motifsRefus(undefined, () => delay('infinite')), candidatureActivitesFailure(500))
    await renderWithApp(CandidatureHistoriqueView, { props: { candidature: CANDIDATURE_PARAMS } })

    expect(await screen.findByText('Les activités n\'ont pas pu être chargées.')).toBeInTheDocument()
  })

  it.each([
    ['kanban', `${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}`],
    ['list', `${KANBAN_PATH}/liste/candidatures/${CANDIDATURE_ALICE}`],
  ])('keeps the panel over the %s when a document is opened', async (_, path) => {
    server.use(candidatureActivites([{ ...ACTIVITE, event_name: 'DocumentAjoute' }]))
    await renderWithApp(CandidatureHistoriqueView, { props: { candidature: CANDIDATURE_PARAMS }, route: `${path}/historique` })

    expect(await screen.findByRole('link', { name: 'document' })).toHaveAttribute('href', `${path}/documents`)
  })
})
