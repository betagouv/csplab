from enum import Enum


class AgentOrganismeRole(Enum):
    SUPERVISEUR = "superviseur"
    AGENT = "agent"


class AgentOffreRole(Enum):
    PUBLICATEUR = "publicateur"
    REDACTEUR = "redacteur"
    LECTEUR = "lecteur"


class AgentRecrutementRole(Enum):
    RESPONSABLE = "responsable"
    RECRUTEUR = "recruteur"
    CONTRIBUTEUR = "contributeur"
