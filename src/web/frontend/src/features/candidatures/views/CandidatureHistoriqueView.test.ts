import type { Activity } from '@/features/activities/types'
import { screen, within } from '@testing-library/vue'
import { describe, expect, it, vi } from 'vitest'
import { ACTIVITE, CANDIDATURE_ALICE, CANDIDATURE_PARAMS } from '@/test/fixtures/candidatures'
import { candidatureActivites } from '@/test/handlers/candidatures'
import { renderWithApp } from '@/test/render'
import { server } from '@/test/server'
import CandidatureHistoriqueView from './CandidatureHistoriqueView.vue'

describe('candidatureHistoriqueView', () => {
  it('lists every activity of the candidature with their count', async () => {
    const requested = vi.fn()
    const eventNames = ['NoteAjoutee', 'CandidatureEtapeModifiee', 'NoteEditee', 'CandidatureRecue'] as Activity['event_name'][]
    const results = eventNames.map(event_name => ({ ...ACTIVITE, event_name }))
    server.use(candidatureActivites(results, requested))
    await renderWithApp(CandidatureHistoriqueView, { props: { candidature: CANDIDATURE_PARAMS } })

    expect(await screen.findByRole('heading', { name: '4 activités récentes' })).toBeInTheDocument()
    expect(within(screen.getByRole('list')).getAllByRole('listitem')).toHaveLength(4)
    expect(requested).toHaveBeenCalledWith(CANDIDATURE_ALICE, null)
  })
})
