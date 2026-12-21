import { screen } from '@testing-library/vue'
import { describe, expect, it, vi } from 'vitest'
import { ACTIVITE, ORGANISME_UUID, RECRUTEMENT_UUID } from '@/test/fixtures/candidatures'
import { recrutementActivities } from '@/test/handlers/recrutements'
import { renderWithApp, setupUser } from '@/test/render'
import { server } from '@/test/server'
import RecrutementHistoriqueView from './RecrutementHistoriqueView.vue'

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
})
