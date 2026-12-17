import { screen, within } from '@testing-library/vue'
import { describe, expect, it } from 'vitest'
import { ORGANISME_UUID } from '@/test/fixtures/candidatures'
import { invitation, RECRUTEMENTS_ARCHIVES, responsable } from '@/test/fixtures/recrutements'
import { recrutementsArchives, recrutementsArchivesFailure } from '@/test/handlers/recrutements'
import { renderWithApp } from '@/test/render'
import { server } from '@/test/server'
import RecrutementsArchivesView from './RecrutementsArchivesView.vue'

describe('recrutementsArchivesView', () => {
  it('shows the responsables apart from their invitations', async () => {
    const [archive] = RECRUTEMENTS_ARCHIVES
    server.use(recrutementsArchives([
      { ...archive, responsables: [responsable('Camille', 'Durand'), invitation('paul.bernard@example.gouv.fr')] },
    ]))
    await renderWithApp(RecrutementsArchivesView, { props: { organismeUuid: ORGANISME_UUID } })

    const row = await screen.findByRole('row', { name: new RegExp(archive.intitule) })
    expect(within(row).getByText('Camille Durand')).toBeInTheDocument()
    expect(within(row).getByRole('button', { name: `+1 invitation en attente pour ${archive.intitule}` })).toBeInTheDocument()
  })

  it('shows an error when the recrutements terminés fail to load', async () => {
    server.use(recrutementsArchivesFailure(500))
    await renderWithApp(RecrutementsArchivesView, { props: { organismeUuid: ORGANISME_UUID } })

    expect(await screen.findByRole('alert')).toHaveTextContent('Une erreur est survenue lors du chargement des recrutements.')
  })
})
