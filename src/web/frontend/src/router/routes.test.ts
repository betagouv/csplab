import type { RouteRecordRaw } from 'vue-router'
import { describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'
import { routes } from './routes'

const ORGANISME_UUID = '00000000-0000-0000-0000-000000000000'
const RECRUTEMENT_UUID = 'aaaaaaaa-0001-0001-0001-000000000001'
const CANDIDATURE_UUID = 'dddddddd-0001-0001-0001-000000000001'

function resolve(path: string) {
  return createRouter({ history: createMemoryHistory(), routes }).resolve(path)
}

describe('organisme scoped routes', () => {
  it.each([
    ['/organismes', 'organismes'],
    [`/organismes/${ORGANISME_UUID}`, 'organisme'],
    [`/organismes/${ORGANISME_UUID}/accueil`, 'organisme-home'],
    [`/organismes/${ORGANISME_UUID}/etapes`, 'organisme-etapes'],
    [`/organismes/${ORGANISME_UUID}/etiquettes`, 'organisme-tags'],
    [`/organismes/${ORGANISME_UUID}/historique`, 'organisme-historique'],
    [`/organismes/${ORGANISME_UUID}/recrutements`, 'recrutements'],
    [`/organismes/${ORGANISME_UUID}/recrutements/archives`, 'recrutements-archives'],
    [`/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}`, 'recrutement-candidatures-kanban'],
    [`/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/liste`, 'recrutement-candidatures'],
    [`/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/candidatures/${CANDIDATURE_UUID}`, 'recrutement-candidature'],
    [`/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/historique`, 'recrutement-historique'],
    [`/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/equipe`, 'recrutement-equipe'],
    [`/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/etapes-recrutement`, 'recrutement-etapes-recrutement'],
  ])('%s resolves to %s', (path, name) => {
    expect(resolve(path).name).toBe(name)
  })

  it('keeps the tab meta on the recrutements list', () => {
    expect(resolve(`/organismes/${ORGANISME_UUID}/recrutements`).meta.tab).toBe('actifs')
    expect(resolve(`/organismes/${ORGANISME_UUID}/recrutements/archives`).meta.tab)
      .toBe('archives')
  })

  it('renders the candidature panel inside the kanban route', () => {
    const route = resolve(`/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/candidatures/${CANDIDATURE_UUID}`)
    expect(route.matched.map(record => record.name)).toContain('recrutement-candidatures-kanban')
    expect(route.params.candidatureUuid).toBe(CANDIDATURE_UUID)
  })

  it('exposes both uuids on a recrutement page', () => {
    expect(resolve(`/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}`).params)
      .toEqual({ organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID })
  })

  it.each([
    '/organismes/pas-un-uuid',
    '/organismes/pas-un-uuid/recrutements',
    `/organismes/${ORGANISME_UUID}/recrutements/archivees`,
    `/organismes/${ORGANISME_UUID}/recrutements/42`,
  ])('%s falls through to not-found', (path) => {
    expect(resolve(path).name).toBe('not-found')
  })
})

describe('tab switching keeps the route params', () => {
  it.each([
    'recrutement-candidatures',
    'recrutement-equipe',
    'recrutement-historique',
  ])('inherits both params when switching to %s', async (name) => {
    const router = createRouter({ history: createMemoryHistory(), routes })
    await router.push(`/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}`)

    await router.push({ name })

    expect(router.currentRoute.value.params).toEqual({
      organismeUuid: ORGANISME_UUID,
      recrutementUuid: RECRUTEMENT_UUID,
    })
  })

  it('inherits the organisme when switching the recrutements tab', async () => {
    const router = createRouter({ history: createMemoryHistory(), routes })
    await router.push(`/organismes/${ORGANISME_UUID}/recrutements`)

    await router.push({ name: 'recrutements-archives' })

    expect(router.currentRoute.value.params).toEqual({ organismeUuid: ORGANISME_UUID })
  })
})

describe('not-found route', () => {
  it('catches unknown paths', () => {
    expect(resolve('/rien-du-tout').name).toBe('not-found')
  })

  it('does not shadow known paths', () => {
    expect(resolve('/').name).toBe('home')
    expect(resolve('/organismes').name).toBe('organismes')
  })
})

type LazyComponent = () => Promise<{ default: unknown }>

function mountedComponents(records: readonly RouteRecordRaw[]): unknown[] {
  return records.flatMap(record => [
    ...(record.component ? [record.component] : []),
    ...Object.values(record.components ?? {}),
    ...mountedComponents(record.children ?? []),
  ])
}

async function screenFile(component: unknown): Promise<string> {
  const resolved = typeof component === 'function' ? (await (component as LazyComponent)()).default : component
  const file = (resolved as { __file?: string }).__file ?? ''
  return file.slice(file.lastIndexOf('/src/') + 1)
}

const SCREEN_FILES = [...new Set(await Promise.all(mountedComponents(routes).map(screenFile)))]

describe('screens mounted by the router', () => {
  it('finds a file for every mounted component', () => {
    expect(SCREEN_FILES).not.toContain('')
  })

  it.each(SCREEN_FILES)('%s is a screen of a views folder', (file) => {
    expect(file).toMatch(/\/views\/[A-Za-z]+View\.vue$/)
  })
})
