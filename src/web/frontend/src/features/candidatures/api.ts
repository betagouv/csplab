import type { ActivitesParams, CandidatureDetail, ChangerEtapeResultat, CreateNotePayload, MotifRefus, MotifRefusOption, NoteVisibilitePayload, PaginatedActiviteList, PaginatedDocumentListeList, PaginatedNoteList, RecrutementListe, UpdateNotePayload } from './types'
import type { CandidatureParams, CandidatureTagParams, NoteParams, NoteTagParams, OrganismeParams, RecrutementParams } from '@/api/params'
import { api } from '@/api/client'

const MAX_PAGE_SIZE = 1_000

export async function getCandidatureDetail(candidature: CandidatureParams): Promise<CandidatureDetail> {
  const { data } = await api.GET(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}',
    { params: { path: candidaturePath(candidature) } },
  )
  return data!
}

export async function getCandidatureListe({ organismeUuid, recrutementUuid }: RecrutementParams): Promise<RecrutementListe> {
  const { data } = await api.GET(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/liste',
    {
      params: {
        path: {
          organisme_uuid: organismeUuid,
          recrutement_uuid: recrutementUuid,
        },
        query: { taille: MAX_PAGE_SIZE },
      },
    },
  )
  return data!
}

export interface EtapeChange {
  etapeCibleUuid: string
  candidatureUuids: string[]
  motifRefus?: MotifRefus
}

export async function patchEtapeCandidatures(
  { organismeUuid, recrutementUuid }: RecrutementParams,
  { etapeCibleUuid, candidatureUuids, motifRefus }: EtapeChange,
): Promise<ChangerEtapeResultat> {
  const { data } = await api.PATCH(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/etape',
    {
      params: {
        path: {
          organisme_uuid: organismeUuid,
          recrutement_uuid: recrutementUuid,
        },
      },
      body: {
        etape_cible_uuid: etapeCibleUuid,
        candidatures: candidatureUuids.map(uuid => ({ candidature_uuid: uuid })),
        motif_refus: motifRefus,
      },
    },
  )
  return data!
}

export async function patchMotifRefus(candidature: CandidatureParams, motifRefus: MotifRefus): Promise<MotifRefusOption> {
  const { data } = await api.PATCH(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/motif-refus',
    {
      params: { path: candidaturePath(candidature) },
      body: { motif_refus: motifRefus },
    },
  )
  return data as MotifRefusOption
}

export async function getMotifsRefus({ organismeUuid }: OrganismeParams): Promise<MotifRefusOption[]> {
  const { data } = await api.GET(
    '/recruteur/organismes/{organisme_uuid}/parametres/motifs-refus',
    {
      params: {
        path: {
          organisme_uuid: organismeUuid,
        },
      },
    },
  )
  return data as MotifRefusOption[]
}

function candidaturePath({ organismeUuid, recrutementUuid, candidatureUuid }: CandidatureParams) {
  return {
    organisme_uuid: organismeUuid,
    recrutement_uuid: recrutementUuid,
    candidature_uuid: candidatureUuid,
  }
}

export async function getCandidatureDocuments(candidature: CandidatureParams): Promise<PaginatedDocumentListeList> {
  const { data } = await api.GET(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/documents',
    { params: { path: candidaturePath(candidature) } },
  )
  return data!
}

export async function getCandidatureNotes(candidature: CandidatureParams): Promise<PaginatedNoteList> {
  const { data } = await api.GET(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/notes',
    { params: { path: candidaturePath(candidature) } },
  )
  return data!
}

export async function createCandidatureNote(candidature: CandidatureParams, payload: CreateNotePayload): Promise<void> {
  await api.POST(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/notes',
    { params: { path: candidaturePath(candidature) }, body: payload },
  )
}

export async function getCandidatureActivites(params: ActivitesParams): Promise<PaginatedActiviteList> {
  const { data } = await api.GET(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/logs',
    { params: { path: candidaturePath(params), query: { limit: params.limit } } },
  )
  return data!
}

export async function updateCandidatureNote(params: NoteParams, payload: UpdateNotePayload): Promise<void> {
  await api.PATCH(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/notes/{note_uuid}',
    { params: { path: { ...candidaturePath(params), note_uuid: params.noteUuid } }, body: payload },
  )
}

export async function updateCandidatureNoteVisibilite(params: NoteParams, payload: NoteVisibilitePayload): Promise<void> {
  await api.PUT(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/notes/{note_uuid}/visibilite',
    { params: { path: { ...candidaturePath(params), note_uuid: params.noteUuid } }, body: payload },
  )
}

export async function deleteCandidatureNote(params: NoteParams): Promise<void> {
  await api.DELETE(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/notes/{note_uuid}',
    { params: { path: { ...candidaturePath(params), note_uuid: params.noteUuid } } },
  )
}

export async function addCandidatureTag({ tagUuid, ...params }: CandidatureTagParams): Promise<void> {
  await api.POST(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/tags',
    { params: { path: candidaturePath(params) }, body: { tag_uuid: tagUuid } },
  )
}

export async function removeCandidatureTag(params: CandidatureTagParams): Promise<void> {
  await api.DELETE(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/tags/{tag_uuid}',
    { params: { path: { ...candidaturePath(params), tag_uuid: params.tagUuid } } },
  )
}

export async function addCandidatureNoteTag({ tagUuid, ...params }: NoteTagParams): Promise<void> {
  await api.POST(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/notes/{note_uuid}/tags',
    { params: { path: { ...candidaturePath(params), note_uuid: params.noteUuid } }, body: { tag_uuid: tagUuid } },
  )
}

export async function removeCandidatureNoteTag(params: NoteTagParams): Promise<void> {
  await api.DELETE(
    '/recruteur/organismes/{organisme_uuid}/recrutements/{recrutement_uuid}/candidatures/{candidature_uuid}/notes/{note_uuid}/tags/{tag_uuid}',
    { params: { path: { ...candidaturePath(params), note_uuid: params.noteUuid, tag_uuid: params.tagUuid } } },
  )
}
