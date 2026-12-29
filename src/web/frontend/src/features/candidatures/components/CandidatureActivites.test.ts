import { screen, within } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { CANDIDATURE_PANEL_ROUTE_NAMES } from '@/router/names'
import { ACTIVITE, CANDIDATURE_ALICE, CANDIDATURE_PARAMS, KANBAN_PATH } from '@/test/fixtures/candidatures'
import { candidatureActivites, candidatureActivitesFailure } from '@/test/handlers/candidatures'
import { renderWithApp } from '@/test/render'
import { server } from '@/test/server'
import CandidatureActivites from './CandidatureActivites.vue'

function renderActivites() {
  return renderWithApp(CandidatureActivites, {
    props: { candidature: CANDIDATURE_PARAMS, historiqueRouteName: CANDIDATURE_PANEL_ROUTE_NAMES.kanban.tabs.historique },
  })
}

describe('candidatureActivites', () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(new Date('2026-09-29T12:00:00'))
  })

  afterEach(() => {
    vi.useRealTimers()
  })

  it('lists the three latest activities with their author, phrase and age', async () => {
    const requested = vi.fn()
    server.use(candidatureActivites([
      ACTIVITE,
      { ...ACTIVITE, event_name: 'CandidatureEtapeModifiee', utilisateur_prenom: 'Paul', utilisateur_nom: 'Bernard' },
      { ...ACTIVITE, event_name: 'NoteSupprimee', utilisateur_prenom: '', utilisateur_nom: '' },
    ], requested))
    await renderActivites()

    const list = await screen.findByRole('list')
    const [note, etape, withoutAuthor] = within(list).getAllByRole('listitem')
    expect(note).toHaveTextContent('Marie Dupont a ajouté une note')
    expect(within(note).getByText('il y a 2 heures')).toBeInTheDocument()
    expect(etape).toHaveTextContent('Paul Bernard a déplacé la candidature')
    expect(withoutAuthor).toHaveTextContent(/^a supprimé une note/)
    expect(requested).toHaveBeenCalledWith(CANDIDATURE_ALICE, '3')
  })

  it('links to the full activity history of the candidature', async () => {
    await renderActivites()

    expect(screen.getByRole('link', { name: 'Voir tout' })).toHaveAttribute('href', `${KANBAN_PATH}/candidatures/${CANDIDATURE_ALICE}/historique`)
    await screen.findByText('La candidature n\'a aucune activité')
  })

  it('describes an activity without a phrase generically', async () => {
    server.use(candidatureActivites([{ ...ACTIVITE, event_name: 'ProfilCandidatCree' }]))
    await renderActivites()

    expect(await screen.findByRole('listitem')).toHaveTextContent('Marie Dupont a effectué une action')
  })

  it('says when the candidature has no activity', async () => {
    await renderActivites()

    expect(await screen.findByText('La candidature n\'a aucune activité')).toBeInTheDocument()
  })

  it('shows an error when the activities cannot be loaded', async () => {
    server.use(candidatureActivitesFailure(500))
    await renderActivites()

    expect(await screen.findByText('Les activités n\'ont pas pu être chargées.')).toBeInTheDocument()
  })
})
