import type { Offer } from './filter'
import userEvent from '@testing-library/user-event'
import { screen } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { normalize } from './filter'
import { mountOffersIsland } from './mount'

const PROJECT_OFFERS = 12
const NURSE_OFFERS = 13
const TELEWORK_PROJECT_OFFERS = 6

const PAGE_HTML = `
<div data-offers-island
     data-testid="island"
     data-json-url="/offres/mixte/donnees.json"
     data-detail-url-template="/offres/mixte/0"
     data-favorite-url-template="/offres/mixte/0/favori"
     data-login-url="/candidate/connexion"
     data-csrf-token="jeton"
     data-per-page="10">
  <form method="get" role="search" data-offers-form>
    <label for="offers-q">Taper un métier</label>
    <input id="offers-q" name="q" type="search" value="">
    <label for="offers-lieu">Localisation</label>
    <select id="offers-lieu" name="lieu">
      <option value="">Toute la France</option>
      <option value="Bretagne">Bretagne</option>
      <option value="Normandie">Normandie</option>
    </select>
    <label for="offers-domaine">Domaine</label>
    <select id="offers-domaine" name="domaine"><option value="">Tous</option></select>
    <label for="offers-structure">Structure</label>
    <select id="offers-structure" name="structure"><option value="">Toutes</option></select>
    <input id="offers-teletravail" name="teletravail" type="checkbox" value="1">
    <label for="offers-teletravail">Télétravail possible</label>
    <button type="submit">Rechercher</button>
  </form>
  <div data-offers-results><h2 data-offers-count>Rendu serveur</h2></div>
</div>
<script id="offers-mixte-favorites" type="application/json">[]</script>`

function makeOffers(): Offer[] {
  return Array.from({ length: PROJECT_OFFERS + NURSE_OFFERS }, (_, index) => {
    const project = index < PROJECT_OFFERS
    const title = project ? 'Chef de projet SI (H/F)' : 'Infirmier(e) en soins généraux (H/F)'
    const domain = project ? 'Numérique et systèmes d\'information' : 'Médical et paramédical'
    return {
      id: index,
      title,
      domain,
      region: index % 2 === 0 ? 'Bretagne' : 'Normandie',
      place: 'Ille-et-Vilaine (35)',
      versant: 'Fonction publique de l\'État',
      employer: 'Ville de Rennes',
      since_label: '17 novembre 2026',
      since: '2026-11-17',
      telework: project && index % 2 === 0,
      haystack: normalize(`${title} ${domain}`),
    }
  })
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

let favoriteAnswer: Response
let fetchMock: ReturnType<typeof vi.fn>

async function mountIsland(): Promise<void> {
  document.body.innerHTML = PAGE_HTML
  const root = screen.getByTestId('island')
  await mountOffersIsland(root, fetchMock as unknown as typeof fetch)
}

beforeEach(() => {
  window.history.replaceState(null, '', '/offres/mixte')
  favoriteAnswer = jsonResponse({ pressed: true })
  fetchMock = vi.fn(async (url: string) =>
    url.endsWith('donnees.json') ? jsonResponse(makeOffers()) : favoriteAnswer,
  )
})

afterEach(() => {
  document.body.innerHTML = ''
})

describe('îlot des filtres des offres', () => {
  it('remplace le rendu serveur après un seul chargement des données', async () => {
    await mountIsland()

    expect(await screen.findByRole('heading', { name: '25 offres d\'emploi trouvées' })).toBeInTheDocument()
    expect(screen.queryByText('Rendu serveur')).not.toBeInTheDocument()
    expect(fetchMock).toHaveBeenCalledTimes(1)
  })

  it('met à jour la liste et le compteur à chaque saisie, sans nouvelle requête', async () => {
    await mountIsland()
    const user = userEvent.setup()

    await user.type(screen.getByLabelText('Taper un métier'), 'projet')

    expect(await screen.findByRole('heading', { name: '12 offres d\'emploi trouvées' })).toBeInTheDocument()
    expect(fetchMock).toHaveBeenCalledTimes(1)
  })

  it('combine la recherche et le télétravail', async () => {
    await mountIsland()
    const user = userEvent.setup()

    await user.type(screen.getByLabelText('Taper un métier'), 'projet')
    await user.click(screen.getByLabelText('Télétravail possible'))

    expect(
      await screen.findByRole('heading', { name: `${TELEWORK_PROJECT_OFFERS} offres d'emploi trouvées` }),
    ).toBeInTheDocument()
  })

  it('filtre par région et garde la requête dans l\'adresse', async () => {
    await mountIsland()
    const user = userEvent.setup()

    await user.selectOptions(screen.getByLabelText('Localisation'), 'Bretagne')

    expect(await screen.findByRole('heading', { name: '13 offres d\'emploi trouvées' })).toBeInTheDocument()
    expect(window.location.search).toBe('?lieu=Bretagne')
  })

  it('annonce l\'absence de résultat', async () => {
    await mountIsland()
    const user = userEvent.setup()

    await user.type(screen.getByLabelText('Taper un métier'), 'zzzzzz')

    expect(await screen.findByText('Aucune offre ne correspond à votre recherche.')).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: '0 offres d\'emploi trouvées' })).toBeInTheDocument()
  })

  it('change de page sans recharger et garde la requête dans les liens', async () => {
    await mountIsland()
    const user = userEvent.setup()

    await user.click(await screen.findByRole('link', { name: '2' }))

    expect(await screen.findAllByRole('link', { name: /Chef de projet|Infirmier/ })).toHaveLength(10)
    expect(window.location.search).toBe('?page=2')
    expect(screen.getByRole('link', { name: '2' })).toHaveAttribute('aria-current', 'page')
  })

  it('lit la page demandée dans l\'adresse au chargement', async () => {
    window.history.replaceState(null, '', '/offres/mixte?page=3')

    await mountIsland()

    expect(await screen.findAllByRole('link', { name: /Infirmier/ })).toHaveLength(5)
    expect(screen.getByRole('link', { name: '3' })).toHaveAttribute('aria-current', 'page')
  })

  it('ne soumet pas le formulaire', async () => {
    await mountIsland()
    const submit = new Event('submit', { cancelable: true })

    screen.getByRole('search').dispatchEvent(submit)

    expect(submit.defaultPrevented).toBe(true)
  })

  it('bascule un favori avec le jeton et la réponse du serveur', async () => {
    await mountIsland()
    const user = userEvent.setup()

    await user.click((await screen.findAllByRole('button', { name: 'Ajouter aux favoris' }))[0])

    expect(await screen.findAllByRole('button', { name: 'Retirer des favoris' })).toHaveLength(1)
    expect(screen.getAllByRole('button', { pressed: true })).toHaveLength(1)
    expect(fetchMock).toHaveBeenLastCalledWith(
      '/offres/mixte/0/favori',
      expect.objectContaining({
        method: 'POST',
        headers: expect.objectContaining({ 'X-CSRFToken': 'jeton', 'Accept': 'application/json' }),
      }),
    )
  })

  it('laisse le bouton intact quand le serveur refuse', async () => {
    favoriteAnswer = jsonResponse({}, 500)
    await mountIsland()
    const user = userEvent.setup()

    await user.click((await screen.findAllByRole('button', { name: 'Ajouter aux favoris' }))[0])

    expect(screen.getAllByRole('button', { pressed: false })).toHaveLength(10)
  })

  it('laisse le rendu serveur en place quand les données ne se chargent pas', async () => {
    fetchMock = vi.fn(async () => jsonResponse({}, 500))

    await mountIsland()

    expect(screen.getByText('Rendu serveur')).toBeInTheDocument()
  })
})
