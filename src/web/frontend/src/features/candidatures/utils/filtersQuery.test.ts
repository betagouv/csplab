import { describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'
import { emptyCandidaturesFilters } from './filters'
import { filtersFromQuery, withFiltersQuery } from './filtersQuery'

const router = createRouter({ history: createMemoryHistory(), routes: [{ path: '/', component: {} }] })

function queryOf(address: string) {
  return router.resolve(address).query
}

describe('filtersQuery', () => {
  it('reads back every filter it writes, and keeps the other parameters', () => {
    const filters = { etapes: ['etape-1', 'etape-2'], tags: ['tag-1'], unreadOnly: true, sentWithinDays: '30' as const }

    const address = router.resolve({ path: '/', query: withFiltersQuery(queryOf('/?autre=1'), filters) }).fullPath

    expect(address).toBe('/?autre=1&etape=etape-1&etape=etape-2&tag=tag-1&unread=true&sent_within=30')
    expect(filtersFromQuery(queryOf(address))).toEqual(filters)
  })

  it('removes the filters that are no longer applied', () => {
    const query = withFiltersQuery(queryOf('/?etape=etape-1&tag=tag-1&unread=true&sent_within=7'), emptyCandidaturesFilters())

    expect(router.resolve({ path: '/', query }).fullPath).toBe('/')
  })

  it.each(['12', 'toString', ''])('ignores the unknown date "%s"', (value) => {
    expect(filtersFromQuery(queryOf(`/?sent_within=${value}&unread=oui`))).toEqual(emptyCandidaturesFilters())
  })
})
