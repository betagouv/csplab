import { screen } from '@testing-library/vue'
import { describe, expect, it, vi } from 'vitest'
import { ACTIVITE, CANDIDATURE_ALICE, ORGANISME_UUID, RECRUTEMENT_DETAIL, RECRUTEMENT_UUID } from '@/test/fixtures/candidatures'
import { CONVERSATION_UUID } from '@/test/fixtures/messages'
import { recrutementActivities, recrutementDetail } from '@/test/handlers/recrutements'
import { renderWithApp, setupUser } from '@/test/render'
import { server } from '@/test/server'
import RecrutementHistoriqueView from './RecrutementHistoriqueView.vue'

const ETAPE_AJOUTEE = { ...ACTIVITE, event_name: 'EtapeAjoutee', object_type: 'recrutement', object_id: RECRUTEMENT_UUID, details: { name: 'Test technique' } } as const

describe('recrutementHistoriqueView', () => {
  it('shows the activity count and requests the next page of 50', async () => {
    const requested = vi.fn()
    server.use(recrutementActivities([ACTIVITE], 51, requested))
    const user = setupUser()
    await renderWithApp(RecrutementHistoriqueView, { props: { organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID } })

    expect(await screen.findByText('51 activités')).toBeInTheDocument()
    await user.click(screen.getByTitle('Page 2'))

    expect(requested).toHaveBeenNthCalledWith(1, '1', '50')
    await vi.waitFor(() => expect(requested).toHaveBeenLastCalledWith('2', '50'))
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
})
