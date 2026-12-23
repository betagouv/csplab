import { describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'
import { isNavItemActive } from '@/components/layout/CspAppShell/navItem'
import { routes } from '@/router/routes'
import { navigationFor } from './navigation'

const ORGANISME_UUID = '00000000-0000-0000-0000-000000000000'
const RECRUTEMENT_UUID = 'aaaaaaaa-0001-0001-0001-000000000001'

const AGENT = { canListOrganismes: false, organismeUuid: ORGANISME_UUID, organismeActionsPending: false, canAccessOrganismeSettings: false }
const SUPERVISEUR = { ...AGENT, canAccessOrganismeSettings: true }
const STAFF = { canListOrganismes: true, organismeUuid: null, organismeActionsPending: false, canAccessOrganismeSettings: true }

function matchedNamesFor(path: string): string[] {
  const resolved = createRouter({ history: createMemoryHistory(), routes }).resolve(path)
  return resolved.matched
    .map(record => record.name)
    .filter((name): name is string => typeof name === 'string')
}

function activeLabelsOn(path: string, items: ReturnType<typeof navigationFor>) {
  const matched = matchedNamesFor(path)
  return items.filter(item => isNavItemActive(item, matched)).map(item => item.label)
}

describe('navigationFor', () => {
  it('gives an agent their recrutements only', () => {
    const items = navigationFor(AGENT)

    expect(items.map(item => item.label)).toEqual(['Accueil', 'Mes recrutements'])
    expect(items[1]?.params).toEqual({ organismeUuid: ORGANISME_UUID })
  })

  it('adds the organisme settings for a superviseur', () => {
    const items = navigationFor(SUPERVISEUR)

    expect(items.map(item => item.label)).toEqual(['Accueil', 'Recrutements', 'Paramètres de l\'organisme'])
    expect(items[2]?.params).toEqual({ organismeUuid: ORGANISME_UUID })
  })

  it('gives a staff user the organismes list in the administrator space', () => {
    expect(navigationFor(STAFF).map(item => item.label)).toEqual(['Gestion des organismes'])
  })

  it('gives a staff user the organisme entries only, once in an organisme', () => {
    const items = navigationFor({ ...STAFF, organismeUuid: ORGANISME_UUID })

    expect(items.map(item => item.label)).toEqual(['Accueil', 'Recrutements', 'Paramètres de l\'organisme'])
  })

  it('waits for the rights of a staff user on an organisme before giving its entries', () => {
    expect(navigationFor({ ...STAFF, organismeUuid: ORGANISME_UUID, organismeActionsPending: true, canAccessOrganismeSettings: false })).toEqual([])
  })

  it('gives nothing to an agent without any organisme', () => {
    expect(navigationFor({ ...AGENT, organismeUuid: null })).toEqual([])
  })
})

describe('nav highlighting against the real route table', () => {
  const items = navigationFor(SUPERVISEUR)

  it.each([
    `/organismes/${ORGANISME_UUID}/recrutements`,
    `/organismes/${ORGANISME_UUID}/recrutements/archives`,
    `/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}`,
    `/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/liste`,
    `/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/historique`,
    `/organismes/${ORGANISME_UUID}/recrutements/${RECRUTEMENT_UUID}/etapes-recrutement`,
  ])('%s highlights only Recrutements', (path) => {
    expect(activeLabelsOn(path, items)).toEqual(['Recrutements'])
  })

  it.each([
    `/organismes/${ORGANISME_UUID}`,
    `/organismes/${ORGANISME_UUID}/etapes`,
  ])('%s highlights only the organisme settings', (path) => {
    expect(activeLabelsOn(path, items)).toEqual(['Paramètres de l\'organisme'])
  })

  it('highlights the staff entry on the organismes list only', () => {
    const staffItems = navigationFor(STAFF)

    expect(activeLabelsOn('/organismes', staffItems)).toEqual(['Gestion des organismes'])
    expect(activeLabelsOn(`/organismes/${ORGANISME_UUID}`, staffItems)).toEqual([])
  })
})
