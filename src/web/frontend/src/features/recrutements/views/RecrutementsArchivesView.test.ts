import { screen } from '@testing-library/vue'
import { describe, expect, it } from 'vitest'
import { ORGANISME_UUID } from '@/test/fixtures/candidatures'
import { recrutementsArchivesFailure } from '@/test/handlers/recrutements'
import { renderWithApp } from '@/test/render'
import { server } from '@/test/server'
import RecrutementsArchivesView from './RecrutementsArchivesView.vue'

describe('recrutementsArchivesView', () => {
  it('shows an error when the recrutements terminés fail to load', async () => {
    server.use(recrutementsArchivesFailure(500))
    await renderWithApp(RecrutementsArchivesView, { props: { organismeUuid: ORGANISME_UUID } })

    expect(await screen.findByRole('alert')).toHaveTextContent('Une erreur est survenue lors du chargement des recrutements.')
  })
})
