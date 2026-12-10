import type { Criteria, Offer } from './filter'
import { computed, createApp, h, ref, shallowRef } from 'vue'
import {
  criteriaToParams,
  fillUrl,
  filterOffers,
  paginate,
  paramsToCriteria,
  parsePage,
  sameCriteria,
} from './filter'
import OffersResults from './OffersResults.vue'

type Fetch = typeof fetch

const FIELD_NAMES = ['q', 'lieu', 'domaine', 'structure'] as const
const DEFAULT_PER_PAGE = 10

function readFavorites(): number[] {
  const script = document.getElementById('offers-mixte-favorites')
  if (!script?.textContent) {
    return []
  }
  try {
    const parsed: unknown = JSON.parse(script.textContent)
    return Array.isArray(parsed) ? parsed.filter((id): id is number => typeof id === 'number') : []
  }
  catch {
    return []
  }
}

function field(form: HTMLFormElement, name: string): HTMLInputElement | HTMLSelectElement | null {
  return form.elements.namedItem(name) as HTMLInputElement | HTMLSelectElement | null
}

function readForm(form: HTMLFormElement): Criteria {
  const checkbox = field(form, 'teletravail') as HTMLInputElement | null
  return {
    q: field(form, 'q')?.value ?? '',
    lieu: field(form, 'lieu')?.value ?? '',
    domaine: field(form, 'domaine')?.value ?? '',
    structure: field(form, 'structure')?.value ?? '',
    teletravail: Boolean(checkbox?.checked),
  }
}

function writeForm(form: HTMLFormElement, criteria: Criteria): void {
  FIELD_NAMES.forEach((name) => {
    const element = field(form, name)
    if (element) {
      element.value = criteria[name]
    }
  })
  const checkbox = field(form, 'teletravail') as HTMLInputElement | null
  if (checkbox) {
    checkbox.checked = criteria.teletravail
  }
}

export async function mountOffersIsland(root: HTMLElement, fetchImpl: Fetch = fetch): Promise<void> {
  const form = root.querySelector<HTMLFormElement>('[data-offers-form]')
  const results = root.querySelector<HTMLElement>('[data-offers-results]')
  const { jsonUrl, detailUrlTemplate, favoriteUrlTemplate, loginUrl, csrfToken, alertUrl } = root.dataset
  if (!form || !results || !jsonUrl || !detailUrlTemplate || !favoriteUrlTemplate) {
    return
  }
  const perPage = Number(root.dataset.perPage) || DEFAULT_PER_PAGE

  let offers: Offer[]
  try {
    const response = await fetchImpl(jsonUrl, {
      credentials: 'same-origin',
      headers: { Accept: 'application/json' },
    })
    if (!response.ok) {
      return
    }
    offers = await response.json() as Offer[]
  }
  catch {
    return
  }

  const all = shallowRef(offers)
  const criteria = ref<Criteria>(readForm(form))
  const requestedPage = ref(parsePage(new URLSearchParams(window.location.search).get('page')))
  const favorites = ref<number[]>(readFavorites())

  const filtered = computed(() => filterOffers(all.value, criteria.value))
  const slice = computed(() => paginate(filtered.value, requestedPage.value, perPage))
  const query = computed(() => criteriaToParams(criteria.value).toString())
  const bellHref = computed(() => {
    const params = new URLSearchParams({
      creation: '1',
      q: criteria.value.q.trim(),
      lieu: criteria.value.lieu,
    })
    return `${alertUrl ?? ''}?${params.toString()}`
  })

  function url(page: number): string {
    const params = criteriaToParams(criteria.value)
    if (page > 1) {
      params.set('page', String(page))
    }
    const text = params.toString()
    return `${window.location.pathname}${text ? `?${text}` : ''}`
  }

  async function toggleFavorite(id: number): Promise<void> {
    try {
      const response = await fetchImpl(fillUrl(favoriteUrlTemplate as string, id), {
        method: 'POST',
        credentials: 'same-origin',
        headers: { 'Accept': 'application/json', 'X-CSRFToken': csrfToken ?? '' },
      })
      if (response.status === 401) {
        const body = await response.json().catch(() => ({})) as { login_url?: string }
        window.location.assign(body.login_url ?? loginUrl ?? '/')
        return
      }
      if (!response.ok) {
        return
      }
      const { pressed } = await response.json() as { pressed: boolean }
      favorites.value = pressed
        ? [...favorites.value.filter(favorite => favorite !== id), id]
        : favorites.value.filter(favorite => favorite !== id)
    }
    catch {
      // Le bouton garde son état : le serveur reste la référence.
    }
  }

  function onFormChange(): void {
    const next = readForm(form as HTMLFormElement)
    if (sameCriteria(next, criteria.value)) {
      return
    }
    criteria.value = next
    requestedPage.value = 1
    window.history.replaceState(null, '', url(1))
  }

  function onPopState(): void {
    const params = new URLSearchParams(window.location.search)
    criteria.value = paramsToCriteria(params)
    requestedPage.value = parsePage(params.get('page'))
    writeForm(form as HTMLFormElement, criteria.value)
  }

  form.addEventListener('input', onFormChange)
  form.addEventListener('change', onFormChange)
  form.addEventListener('submit', (event) => {
    event.preventDefault()
    onFormChange()
  })
  window.addEventListener('popstate', onPopState)

  createApp({
    setup() {
      return () => h(OffersResults, {
        offers: slice.value.items,
        total: slice.value.total,
        page: slice.value.page,
        pageCount: slice.value.pageCount,
        favorites: favorites.value,
        query: query.value,
        bellHref: bellHref.value,
        csrfToken: csrfToken ?? '',
        nextUrl: url(requestedPage.value),
        detailUrl: (id: number) => fillUrl(detailUrlTemplate, id),
        favoriteUrl: (id: number) => fillUrl(favoriteUrlTemplate, id),
        onRendered: () => {
          results.dispatchEvent(new CustomEvent('htmx:afterSwap', {
            bubbles: true,
            detail: { target: results },
          }))
        },
        onPage: (page: number) => {
          requestedPage.value = page
          window.history.pushState(null, '', url(page))
        },
        onFavorite: (id: number) => {
          void toggleFavorite(id)
        },
      })
    },
  }).mount(results)
}
