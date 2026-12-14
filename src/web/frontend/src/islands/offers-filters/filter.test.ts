import type { Criteria, Offer } from './filter'
import { describe, expect, it } from 'vitest'
import {
  countLabel,
  criteriaToParams,
  EMPTY_CRITERIA,
  fillUrl,
  filterOffers,
  matchesQuery,
  normalize,
  paginate,
  paramsToCriteria,
  parsePage,
} from './filter'
import fixture from './offers.fixture.json'

const OFFER_COUNT = 500
const PER_PAGE = 10

function buildOffers(): Offer[] {
  const haystacks = new Map(
    fixture.haystackKeys.map((key, index) => [`${key[0]}|${key[1]}`, fixture.haystacks[index]]),
  )
  return fixture.rows.map(([id, title, domain, region, versant, telework]) => ({
    id,
    title: fixture.titles[title],
    domain: fixture.domains[domain],
    region: fixture.regions[region],
    place: '',
    versant: fixture.versants[versant],
    badge: '',
    employer: '',
    since_label: '',
    since: '',
    telework: telework === 1,
    haystack: haystacks.get(`${fixture.titles[title]}|${fixture.domains[domain]}`) as string,
  }))
}

const offers = buildOffers()

function criteria(overrides: Partial<Criteria>): Criteria {
  return { ...EMPTY_CRITERIA, ...overrides }
}

function ids(found: Offer[]): number[] {
  return found.map(offer => offer.id)
}

describe('filtrage identique au serveur (jeu de 500 offres)', () => {
  it('garde les 500 offres sans critère', () => {
    expect(filterOffers(offers, EMPTY_CRITERIA)).toHaveLength(OFFER_COUNT)
  })

  it.each([
    [{ q: 'infirmier' }, 46],
    [{ teletravail: true }, 117],
    [{ q: 'projet' }, 21],
    [{ q: 'infirmier', lieu: 'Nouvelle-Aquitaine' }, 9],
    [{ q: 'projet', teletravail: true }, 11],
    [{ q: 'projet', teletravail: true, lieu: 'Île-de-France' }, 1],
    [{ q: 'zzzzzz' }, 0],
  ])('donne le total attendu pour %j', (overrides, total) => {
    expect(filterOffers(offers, criteria(overrides))).toHaveLength(total)
  })

  it('conserve l\'ordre du serveur', () => {
    const found = ids(filterOffers(offers, criteria({ q: 'infirmier' })))

    expect(found).toEqual(ids(offers).filter(id => found.includes(id)))
  })

  it('retrouve la normalisation du serveur dans chaque texte indexé', () => {
    const rebuilt = offers.map(offer => normalize(`${offer.title} ${offer.domain}`))

    expect(rebuilt).toEqual(offers.map(offer => offer.haystack))
  })

  it('combine domaine et structure par égalité stricte', () => {
    const found = filterOffers(offers, criteria({
      domaine: 'Médical et paramédical',
      structure: 'Fonction publique Hospitalière',
    }))

    expect(found.length).toBeGreaterThan(0)
    expect(found.every(offer => offer.domain === 'Médical et paramédical')).toBe(true)
    expect(found.every(offer => offer.versant === 'Fonction publique Hospitalière')).toBe(true)
  })
})

describe('correspondance du texte', () => {
  it('ignore les accents, la casse et les marques « (e) »', () => {
    expect(normalize('Éducateur(trice) Infirmier(e)s')).toBe('educateur(trice) infirmiers')
    expect(matchesQuery('INFIRMIÈRE', normalize('Infirmier(e) scolaire'))).toBe(true)
  })

  it('retire les e et s finaux de chaque mot demandé', () => {
    expect(matchesQuery('projets', 'chef de projet si')).toBe(true)
    expect(matchesQuery('chefs', 'chef de projet si')).toBe(true)
  })

  it('exige tous les mots, dans n\'importe quel ordre', () => {
    expect(matchesQuery('si projet', 'chef de projet si')).toBe(true)
    expect(matchesQuery('projet cuisine', 'chef de projet si')).toBe(false)
  })

  it('ne tient pas compte des espaces autour de la requête', () => {
    expect(filterOffers(offers, criteria({ q: '  projet  ' }))).toHaveLength(
      filterOffers(offers, criteria({ q: 'projet' })).length,
    )
  })
})

describe('pagination', () => {
  it('coupe en pages de dix', () => {
    const slice = paginate(offers, 1, PER_PAGE)

    expect(slice.items).toHaveLength(PER_PAGE)
    expect(slice.pageCount).toBe(OFFER_COUNT / PER_PAGE)
    expect(slice.total).toBe(OFFER_COUNT)
  })

  it('renvoie la dernière page quand la page demandée est hors limites', () => {
    expect(paginate(offers, 99, PER_PAGE).page).toBe(OFFER_COUNT / PER_PAGE)
    expect(paginate(offers, 0, PER_PAGE).page).toBe(OFFER_COUNT / PER_PAGE)
  })

  it('garde une page vide quand il n\'y a aucun résultat', () => {
    expect(paginate([], 1, PER_PAGE)).toEqual({ items: [], page: 1, pageCount: 1, total: 0 })
  })

  it('lit un numéro de page invalide comme la première page', () => {
    expect(parsePage('abc')).toBe(1)
    expect(parsePage(null)).toBe(1)
    expect(parsePage('2.5')).toBe(1)
    expect(parsePage(' 3 ')).toBe(3)
  })

  it('lit le 3e groupe de 10 pour 21 résultats avec une seule offre', () => {
    const found = filterOffers(offers, criteria({ q: 'projet' }))

    expect(paginate(found, 3, PER_PAGE).items).toHaveLength(1)
  })

  it('lit le 2e groupe de 10 pour 11 résultats avec une seule offre', () => {
    const found = filterOffers(offers, criteria({ q: 'projet', teletravail: true }))

    expect(paginate(found, 2, PER_PAGE).items).toHaveLength(1)
  })
})

describe('libellé du compteur', () => {
  it.each([
    [0, '0 offres d\'emploi trouvées'],
    [1, '1 offre d\'emploi trouvée'],
    [2, '2 offres d\'emploi trouvées'],
    [500, '500 offres d\'emploi trouvées'],
  ])('écrit %i correctement', (total, label) => {
    expect(countLabel(total)).toBe(label)
  })
})

describe('adresses', () => {
  it('passe les critères dans l\'adresse et les relit', () => {
    const wanted = criteria({ q: 'projet', lieu: 'Île-de-France', teletravail: true })

    expect(paramsToCriteria(criteriaToParams(wanted))).toEqual(wanted)
    expect(criteriaToParams(EMPTY_CRITERIA).toString()).toBe('')
  })

  it('remplace l\'identifiant fictif d\'un modèle d\'adresse', () => {
    expect(fillUrl('/offres/mixte/0', 42)).toBe('/offres/mixte/42')
    expect(fillUrl('/offres/mixte/0/favori', 7)).toBe('/offres/mixte/7/favori')
  })
})
