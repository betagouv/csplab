export interface OrganismeParams {
  organismeUuid: string
}

export interface TagParams extends OrganismeParams {
  tagUuid: string
}

export interface OrganismeAgentParams extends OrganismeParams {
  agentUuid: string
}

export interface RecrutementParams extends OrganismeParams {
  recrutementUuid: string
}

export interface MembreTagParams extends RecrutementParams {
  agentUuid: string
  tagUuid: string
}

export interface CandidatureParams extends RecrutementParams {
  candidatureUuid: string
}

export interface TagParams extends OrganismeParams {
  tagUuid: string
}

export interface CandidatureTagParams extends CandidatureParams {
  tagUuid: string
}

export interface DocumentParams extends CandidatureParams {
  documentUuid: string
}

export interface NoteParams extends CandidatureParams {
  noteUuid: string
}

export interface NoteTagParams extends NoteParams {
  tagUuid: string
}

export interface ConversationParams extends CandidatureParams {
  conversationUuid: string
}
