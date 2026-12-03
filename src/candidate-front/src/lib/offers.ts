export interface Offer {
  id: number
  title: string
  domain: string
  region: string
  place: string
  versant: string
  employer: string
  since: string
  telework: boolean
}

export interface Employer {
  id: number
  name: string
}

export interface OffersPage {
  search: {
    query: string
    region: string
    domain: string
    versant: string
    telework: boolean
    employer: Employer | null
    position: [number, number] | null
    distance: number | null
  }
  total: number
  offers: Offer[]
  page: { number: number, previous: number | null, next: number | null, count: number, range: (number | null)[] }
  favorites: number[]
  csrf_token: string
  options: { regions: string[], domains: string[], versants: string[], distances: number[] }
}

export interface OfferDetail {
  offer: Offer
  favorite: boolean
  missions: string[]
  profile: string[]
}

const longDate = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' })

export function formatSince(isoDate: string): string {
  return longDate.format(new Date(`${isoDate}T00:00:00`))
}

export function plural(count: number, word: string): string {
  return count > 1 ? `${word}s` : word
}

export function pageUrl(current: URL, page: number): string {
  const params = new URLSearchParams(current.search)
  params.set('page', String(page))
  return `?${params}`
}
