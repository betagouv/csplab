import type { ActivitesParams } from './types'
import type { CandidatureParams, DocumentParams, RecrutementParams } from '@/api/params'
import { defineQueryOptions } from '@pinia/colada'
import { checkCandidatureDocument } from '@/api/documents'
import { candidatureKeys, recrutementKeys } from '@/api/queryKeys'
import { getCandidatureActivites, getCandidatureDetail, getCandidatureDocuments, getCandidatureListe, getCandidatureNotes } from './api'

export const candidatureListeQuery = defineQueryOptions((params: RecrutementParams) => {
  return {
    key: recrutementKeys.liste(params),
    query: () => getCandidatureListe(params),
  }
})

export const candidatureDetailQuery = defineQueryOptions((params: CandidatureParams) => {
  return {
    key: candidatureKeys.detail(params),
    query: () => getCandidatureDetail(params),
  }
})

export const candidatureDocumentsQuery = defineQueryOptions((params: CandidatureParams) => {
  return {
    key: candidatureKeys.documents(params),
    query: () => getCandidatureDocuments(params),
  }
})

export const candidatureNotesQuery = defineQueryOptions((params: CandidatureParams) => {
  return {
    key: candidatureKeys.notes(params),
    query: () => getCandidatureNotes(params),
  }
})

export const candidatureDocumentCheckQuery = defineQueryOptions((params: DocumentParams) => {
  return {
    key: candidatureKeys.document(params),
    query: () => checkCandidatureDocument(params),
  }
})

export const candidatureActivitesQuery = defineQueryOptions((params: ActivitesParams) => {
  return {
    key: candidatureKeys.activitesList(params),
    query: () => getCandidatureActivites(params),
    // other people add lines too, which no mutation here can invalidate
    staleTime: 0,
  }
})
