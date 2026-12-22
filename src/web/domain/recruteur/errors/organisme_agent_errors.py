from uuid import UUID

from ddd.domain_errors import DomainError


class OrganismeAgentError(DomainError):
    pass


class AgentDejaRattache(OrganismeAgentError):
    def __init__(self, organisme_id: UUID, agent_id: UUID):
        super().__init__(
            f"Agent {agent_id} is already attached to organisme {organisme_id}"
        )
        self.organisme_id = organisme_id
        self.agent_id = agent_id


class AgentNonRattache(OrganismeAgentError):
    def __init__(self, organisme_id: UUID, agent_id: UUID):
        super().__init__(
            f"Agent {agent_id} is not attached to organisme {organisme_id}"
        )
        self.organisme_id = organisme_id
        self.agent_id = agent_id


class AgentOrganismeRevoque(OrganismeAgentError):
    def __init__(self, organisme_id: UUID, agent_id: UUID):
        super().__init__(f"Agent {agent_id} was revoked from organisme {organisme_id}")
        self.organisme_id = organisme_id
        self.agent_id = agent_id


class RoleOrganismePropreNonModifiable(OrganismeAgentError):
    def __init__(self, agent_id: UUID):
        super().__init__(f"Agent {agent_id} cannot change their own organisme role")
        self.agent_id = agent_id
