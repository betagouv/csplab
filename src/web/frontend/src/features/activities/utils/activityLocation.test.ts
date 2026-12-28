import type { ActivityLink, ActivityLinkScope } from './activityLocation'
import { describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'
import { routes } from '@/router/routes'
import { activityLocation } from './activityLocation'

const ORGANISME_UUID = '00000000-0000-0000-0000-000000000000'
const RECRUTEMENT_UUID = 'aaaaaaaa-0001-0001-0001-000000000001'
const OTHER_RECRUTEMENT_UUID = 'aaaaaaaa-0002-0002-0002-000000000002'
const CANDIDATURE_UUID = 'dddddddd-0001-0001-0001-000000000001'
const CONVERSATION_UUID = 'cccccccc-0001-0001-0001-000000000001'

const ORGANISME = `/organismes/${ORGANISME_UUID}`
const CANDIDATURE = `${ORGANISME}/recrutements/${RECRUTEMENT_UUID}/candidatures/${CANDIDATURE_UUID}`
const LISTE_CANDIDATURE = `${ORGANISME}/recrutements/${RECRUTEMENT_UUID}/liste/candidatures/${CANDIDATURE_UUID}`

const RECRUTEMENT_SCOPE: ActivityLinkScope = { organismeUuid: ORGANISME_UUID, recrutementUuid: RECRUTEMENT_UUID, canCustomizeRecrutementEtapes: true }

function path(link: ActivityLink, scope: ActivityLinkScope): string | undefined {
  const location = activityLocation(link, scope)
  return location && createRouter({ history: createMemoryHistory(), routes }).resolve(location).path
}

describe('activityLocation', () => {
  it.each<[ActivityLink, string]>([
    [{ target: 'conversation', candidatureUuid: CANDIDATURE_UUID, conversationUuid: CONVERSATION_UUID }, `${CANDIDATURE}/messages/${CONVERSATION_UUID}`],
    [{ target: 'documents', candidatureUuid: CANDIDATURE_UUID }, `${CANDIDATURE}/documents`],
    [{ target: 'candidature', candidatureUuid: CANDIDATURE_UUID }, CANDIDATURE],
    [{ target: 'recrutement', recrutementUuid: OTHER_RECRUTEMENT_UUID }, `${ORGANISME}/recrutements/${OTHER_RECRUTEMENT_UUID}`],
    [{ target: 'recrutementEtapes', recrutementUuid: OTHER_RECRUTEMENT_UUID }, `${ORGANISME}/recrutements/${OTHER_RECRUTEMENT_UUID}/etapes-recrutement`],
    [{ target: 'organismeEtapes' }, `${ORGANISME}/etapes`],
    [{ target: 'organismeTags' }, `${ORGANISME}/etiquettes`],
  ])('leads %o to %s', (link, expected) => {
    expect(path(link, RECRUTEMENT_SCOPE)).toBe(expected)
  })

  it('keeps the candidatures layout of the panel', () => {
    const link: ActivityLink = { target: 'documents', candidatureUuid: CANDIDATURE_UUID }

    expect(path(link, { ...RECRUTEMENT_SCOPE, candidaturesLayout: 'liste' })).toBe(`${LISTE_CANDIDATURE}/documents`)
  })

  it('leads nowhere for the etapes of a recrutement the user cannot customize', () => {
    const link: ActivityLink = { target: 'recrutementEtapes', recrutementUuid: RECRUTEMENT_UUID }

    expect(path(link, { ...RECRUTEMENT_SCOPE, canCustomizeRecrutementEtapes: false })).toBeUndefined()
  })

  it('leads nowhere for a candidature outside a recrutement', () => {
    const link: ActivityLink = { target: 'candidature', candidatureUuid: CANDIDATURE_UUID }

    expect(path(link, { organismeUuid: ORGANISME_UUID })).toBeUndefined()
  })
})
