import { reactive, watch } from 'vue'

export const COMPARISON_LIMIT = 3

const STORAGE_KEY = 'csplab:offer-selection'
const SORT_INPUT_ID = 'offers-sort'
const SORT_VALUE = 'correspondance'

export interface ComparedOffer {
  id: number
  title: string
  employer: string
  place: string
  skills: string[]
}

interface Stored {
  profile: string[]
  compared: ComparedOffer[]
}

function readCatalog(): Record<string, string> {
  const script = document.getElementById('skills-catalog')
  return script?.textContent ? JSON.parse(script.textContent) as Record<string, string> : {}
}

export const skillLabels = readCatalog()

function load(): Stored {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '{}') as Partial<Stored>
    return {
      profile: Array.isArray(stored.profile) ? stored.profile.filter(slug => slug in skillLabels) : [],
      compared: Array.isArray(stored.compared) ? stored.compared.slice(0, COMPARISON_LIMIT) : [],
    }
  }
  catch {
    return { profile: [], compared: [] }
  }
}

export const selection = reactive({ ...load(), message: '' })

watch(
  () => [selection.profile, selection.compared],
  () => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({ profile: selection.profile, compared: selection.compared }))
    }
    catch {}
  },
  { deep: true },
)

export function splitSkills(skills: string): string[] {
  return skills.split(',').filter(Boolean)
}

export function matchPercent(profile: string[], offerSkills: string[]): number {
  const required = new Set(offerSkills)
  if (required.size === 0) {
    return 0
  }
  const owned = [...required].filter(slug => profile.includes(slug)).length
  return Math.round((100 * owned) / required.size)
}

export function setSkill(slug: string, checked: boolean): void {
  const chosen = new Set(selection.profile)
  if (checked) {
    chosen.add(slug)
  }
  else {
    chosen.delete(slug)
  }
  selection.profile = Object.keys(skillLabels).filter(key => chosen.has(key))
  const count = selection.profile.length
  selection.message = count
    ? `Profil enregistré : ${count} compétence${count > 1 ? 's' : ''}. Correspondances mises à jour.`
    : 'Profil vide : les correspondances ne sont plus affichées.'
}

export function isCompared(offerId: number): boolean {
  return selection.compared.some(offer => offer.id === offerId)
}

export function addToComparison(offer: ComparedOffer): void {
  if (isCompared(offer.id)) {
    return
  }
  if (selection.compared.length >= COMPARISON_LIMIT) {
    selection.message = 'Vous comparez déjà trois offres. Retirez-en une pour en ajouter une autre.'
    return
  }
  selection.compared.push(offer)
  selection.message = `Offre ajoutée à la comparaison (${selection.compared.length} sur ${COMPARISON_LIMIT}).`
}

export function removeFromComparison(offerId: number): void {
  selection.compared = selection.compared.filter(offer => offer.id !== offerId)
  selection.message = `Offre retirée de la comparaison (${selection.compared.length} sur ${COMPARISON_LIMIT}).`
}

function profileParam(): string {
  return selection.profile.join(',')
}

function refreshSortedResults(): void {
  const sort = document.getElementById(SORT_INPUT_ID)
  if (!(sort instanceof HTMLInputElement) || !sort.checked) {
    return
  }
  const shown = new URLSearchParams(window.location.search).get('profil') ?? ''
  if (shown !== profileParam()) {
    sort.dispatchEvent(new Event('change', { bubbles: true }))
  }
}

export function syncSortWithProfile(): void {
  document.addEventListener('htmx:configRequest', (event) => {
    const { parameters } = (event as CustomEvent<{ parameters: Record<string, string> }>).detail
    if (parameters.tri === SORT_VALUE && selection.profile.length > 0) {
      parameters.profil = profileParam()
    }
  })
  document.addEventListener('htmx:historyRestore', refreshSortedResults)
  watch(() => selection.profile, refreshSortedResults)
  if (document.readyState === 'complete') {
    refreshSortedResults()
  }
  else {
    document.addEventListener('DOMContentLoaded', refreshSortedResults)
  }
}
