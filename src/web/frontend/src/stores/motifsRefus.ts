import type { OrganismeParams } from '@/api/params'
import { defineQueryOptions } from '@pinia/colada'
import { getMotifsRefus } from '@/api/organismes'
import { organismeKeys } from '@/api/queryKeys'

export const motifsRefusQuery = defineQueryOptions((params: OrganismeParams) => {
  return {
    key: organismeKeys.motifsRefus(params),
    query: () => getMotifsRefus(params),
  }
})
