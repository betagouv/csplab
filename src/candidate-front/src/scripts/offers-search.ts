import { navigate } from 'astro:transitions/client'

const FILTER_NAVIGATION = 'offers-filter'
const FORM_SELECTOR = '[data-offers-form]'
const ANNOUNCE_DELAY_MS = 100

let scrollBeforeFilter = 0

function searchUrl(form: HTMLFormElement): string {
  const params = new URLSearchParams()
  for (const [name, value] of new FormData(form)) {
    if (typeof value === 'string' && value !== '') {
      params.append(name, value)
    }
  }
  const query = params.toString()
  return query ? `${form.action}?${query}` : form.action
}

function search(form: HTMLFormElement): void {
  scrollBeforeFilter = window.scrollY
  void navigate(searchUrl(form), { info: FILTER_NAVIGATION })
}

document.addEventListener('change', (event) => {
  const form = (event.target as Element).closest?.<HTMLFormElement>(FORM_SELECTOR)
  if (form) {
    search(form)
  }
})

document.addEventListener('submit', (event) => {
  const form = (event.target as Element).closest?.<HTMLFormElement>(FORM_SELECTOR)
  if (form) {
    event.preventDefault()
    search(form)
  }
})

document.addEventListener('astro:before-preparation', () => {
  document.getElementById('results-zone')?.setAttribute('aria-busy', 'true')
})

document.addEventListener('astro:before-swap', (event) => {
  if (event.info !== FILTER_NAVIGATION) {
    event.newDocument.querySelector(FORM_SELECTOR)?.removeAttribute('data-astro-transition-persist')
  }
})

document.addEventListener('astro:after-swap', () => {
  const heading = document.querySelector('#results-zone h2')
  const liveRegion = document.getElementById('results-live-region')
  if (heading && liveRegion) {
    liveRegion.textContent = ''
    setTimeout(() => {
      liveRegion.textContent = heading.textContent?.trim() ?? ''
    }, ANNOUNCE_DELAY_MS)
  }
})

document.addEventListener('astro:after-swap', () => {
  if (scrollBeforeFilter) {
    window.scrollTo({ top: scrollBeforeFilter, behavior: 'instant' })
    scrollBeforeFilter = 0
  }
})
