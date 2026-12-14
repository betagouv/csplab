export interface Offer {
  id: number
  title: string
  domain: string
  region: string
  place: string
  versant: string
  badge: string
  employer: string
  since_label: string
  since: string
  telework: boolean
  haystack: string
}

export interface Criteria {
  q: string
  lieu: string
  domaine: string
  structure: string
  teletravail: boolean
}

export interface PageSlice<T> {
  items: T[]
  page: number
  pageCount: number
  total: number
}

export const EMPTY_CRITERIA: Criteria = {
  q: '',
  lieu: '',
  domaine: '',
  structure: '',
  teletravail: false,
}

const COMBINING_MARKS = /[\u0300-\u036F]/g
const GENDER_SUFFIX = /\((?:e|s|es)\)/g
const TRAILING_E_OR_S = /[es]+$/

export function normalize(text: string): string {
  return text
    .toLowerCase()
    .replace(GENDER_SUFFIX, '')
    .normalize('NFD')
    .replace(COMBINING_MARKS, '')
}

export function matchesQuery(query: string, haystack: string): boolean {
  return normalize(query)
    .split(/\s+/)
    .filter(Boolean)
    .every(word => haystack.includes(word.replace(TRAILING_E_OR_S, '')))
}

export function filterOffers(offers: readonly Offer[], criteria: Criteria): Offer[] {
  const query = criteria.q.trim()
  return offers.filter(offer =>
    (!query || matchesQuery(query, offer.haystack))
    && (!criteria.lieu || offer.region === criteria.lieu)
    && (!criteria.domaine || offer.domain === criteria.domaine)
    && (!criteria.structure || offer.versant === criteria.structure)
    && (!criteria.teletravail || offer.telework),
  )
}

export function parsePage(raw: string | null | undefined): number {
  const text = (raw ?? '').trim()
  return /^[+-]?\d+$/.test(text) ? Number.parseInt(text, 10) : 1
}

export function paginate<T>(items: readonly T[], requested: number, perPage: number): PageSlice<T> {
  const pageCount = Math.max(1, Math.ceil(items.length / perPage))
  const page = requested < 1 || requested > pageCount ? pageCount : requested
  const start = (page - 1) * perPage
  return { items: items.slice(start, start + perPage), page, pageCount, total: items.length }
}

export function countLabel(total: number): string {
  const plural = total === 1 ? '' : 's'
  return `${total} offre${plural} d'emploi trouvée${plural}`
}

export function criteriaToParams(criteria: Criteria): URLSearchParams {
  const params = new URLSearchParams()
  if (criteria.q.trim()) {
    params.set('q', criteria.q.trim())
  }
  if (criteria.lieu) {
    params.set('lieu', criteria.lieu)
  }
  if (criteria.domaine) {
    params.set('domaine', criteria.domaine)
  }
  if (criteria.structure) {
    params.set('structure', criteria.structure)
  }
  if (criteria.teletravail) {
    params.set('teletravail', '1')
  }
  return params
}

export function paramsToCriteria(params: URLSearchParams): Criteria {
  return {
    q: params.get('q') ?? '',
    lieu: params.get('lieu') ?? '',
    domaine: params.get('domaine') ?? '',
    structure: params.get('structure') ?? '',
    teletravail: params.get('teletravail') === '1',
  }
}

export function sameCriteria(a: Criteria, b: Criteria): boolean {
  return a.q === b.q
    && a.lieu === b.lieu
    && a.domaine === b.domaine
    && a.structure === b.structure
    && a.teletravail === b.teletravail
}

export function fillUrl(template: string, id: number): string {
  return template.replace(/\/0(?=\/|$)/, `/${id}`)
}
