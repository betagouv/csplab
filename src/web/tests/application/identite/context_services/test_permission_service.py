from collections.abc import Callable
from uuid import UUID, uuid4

import pytest
from django.utils import timezone

from application.identite.context_services.permission_service import (
    _RESPONSABLE_D_UN_RECRUTEMENT_REQUIS,
    _ROLES_RECRUTEMENT_REQUIS,
    _ROLES_REQUIS,
    _SANS_ROLE_RECRUTEMENT_REQUIS,
    PermissionService,
)
from domain.commons.errors.organisme_errors import OrganismeNexistePas
from domain.identite.entities.utilisateurs import Utilisateur
from domain.identite.errors.organisme_permission_errors import (
    AccesOrganismeRefuse,
    AccesRecrutementInconnu,
    AccesRecrutementRefuse,
    OperationOrganismeRefusee,
    OrganismeInaccessible,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.organisme_agent_errors import (
    RoleOrganismePropreNonModifiable,
)
from domain.recruteur.errors.recrutement_agent_errors import RoleRecrutementNonAutorise
from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.users.models import UserModel
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeAgentDjangoFactory,
    OrganismeDjangoFactory,
    create_organisme_with_agent,
)
from infrastructure.factories.identite.utilisateur_factory import UtilisateurFactory
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
    RecrutementDjangoFactory,
)

pytestmark = pytest.mark.django_db


STAFF_SEULEMENT_SANS_ORGANISME_ACTIONS = [
    PermissionAction.CREATE_ORGANISME,
    PermissionAction.LIST_ORGANISMES,
]

STAFF_SEULEMENT_AVEC_ORGANISME_ACTIONS = [
    PermissionAction.UPDATE_ORGANISME,
]

SUPERVISEUR_ET_STAFF_ACTIONS = [
    PermissionAction.GET_ORGANISME,
    PermissionAction.INITIALIZE_ORGANISME_STEPS,
    PermissionAction.UPDATE_ORGANISME_STEPS,
    PermissionAction.LIST_ORGANISME_AGENTS,
    PermissionAction.LIST_ORGANISME_LOGS,
    PermissionAction.ATTACH_ORGANISME_AGENT,
    PermissionAction.UPDATE_ORGANISME_AGENT,
    PermissionAction.REVOKE_ORGANISME_AGENT,
    PermissionAction.SET_RECRUTEMENTS_RESPONSABLE,
    PermissionAction.CREATE_TAG,
    PermissionAction.UPDATE_TAG,
    PermissionAction.DELETE_TAG,
]

SUPERVISEUR_OU_AGENT_RESPONSABLE_D_UN_RECRUTEMENT_ACTIONS = [
    PermissionAction.SEARCH_AGENT,
    PermissionAction.CREATE_AGENT,
]

SUPERVISEUR_OU_AGENT_SANS_RECRUTEMENT_ACTIONS = [
    PermissionAction.LIST_RECRUTEMENTS,
    PermissionAction.GET_OFFRE,
    PermissionAction.LIST_OFFRES,
    PermissionAction.LIST_OFFRE_LOGS,
    PermissionAction.GET_MOTIFS_REFUS,
    PermissionAction.LIST_TAGS,
]

SUPERVISEUR_OU_AGENT_AVEC_RECRUTEMENT_ACTIONS = [
    PermissionAction.GET_RECRUTEMENT,
    PermissionAction.LIST_RECRUTEMENT_LOGS,
    PermissionAction.GET_CANDIDATURE,
    PermissionAction.LIST_CANDIDATURE_LOGS,
    PermissionAction.READ_DOCUMENT,
    PermissionAction.LIST_DOCUMENTS,
    PermissionAction.LIST_NOTES,
    PermissionAction.CREATE_NOTE,
    PermissionAction.UPDATE_NOTE,
    PermissionAction.DELETE_NOTE,
    PermissionAction.LIST_CONVERSATIONS,
    PermissionAction.READ_CONVERSATION,
    PermissionAction.CREATE_CONVERSATION,
    PermissionAction.REPLY_CONVERSATION,
]
SUPERVISEUR_OU_AGENT_AVEC_RESPONSABLE_ACTIONS = [
    PermissionAction.GET_RECRUTEMENT_ETAPES,
    PermissionAction.UPDATE_RECRUTEMENT_ETAPES,
    PermissionAction.INIT_RECRUTEMENT_ETAPES,
    PermissionAction.LIST_RECRUTEMENT_AGENTS,
    PermissionAction.ADD_RECRUTEMENT_AGENT,
    PermissionAction.UPDATE_RECRUTEMENT_AGENT,
    PermissionAction.REVOKE_RECRUTEMENT_AGENT,
    PermissionAction.MANAGE_TAG_ON_MEMBER,
]

SUPERVISEUR_OU_AGENT_AVEC_RESPONSABLE_OU_RECRUTEUR_ACTIONS = [
    PermissionAction.CHANGE_ETAPE_CANDIDATURES,
    PermissionAction.UPDATE_MOTIF_REFUS,
    PermissionAction.MANAGE_TAG_ON_APPLICATION,
]

SUPERVISEUR_SEUL_AVEC_RECRUTEMENT_ACTIONS = [
    PermissionAction.GRANT_RECRUTEMENT_RESPONSABLE,
]

SUPERVISEUR_ACTIONS = (
    SUPERVISEUR_ET_STAFF_ACTIONS
    + SUPERVISEUR_OU_AGENT_RESPONSABLE_D_UN_RECRUTEMENT_ACTIONS
    + SUPERVISEUR_OU_AGENT_SANS_RECRUTEMENT_ACTIONS
    + SUPERVISEUR_OU_AGENT_AVEC_RECRUTEMENT_ACTIONS
    + SUPERVISEUR_OU_AGENT_AVEC_RESPONSABLE_ACTIONS
    + SUPERVISEUR_OU_AGENT_AVEC_RESPONSABLE_OU_RECRUTEUR_ACTIONS
    + SUPERVISEUR_SEUL_AVEC_RECRUTEMENT_ACTIONS
)

SUPERVISEUR_ACTIONS_SANS_RECRUTEMENT = (
    SUPERVISEUR_ET_STAFF_ACTIONS
    + SUPERVISEUR_OU_AGENT_RESPONSABLE_D_UN_RECRUTEMENT_ACTIONS
    + SUPERVISEUR_OU_AGENT_SANS_RECRUTEMENT_ACTIONS
)

RECRUTEMENT_ACTIONS = (
    SUPERVISEUR_OU_AGENT_AVEC_RECRUTEMENT_ACTIONS
    + SUPERVISEUR_OU_AGENT_AVEC_RESPONSABLE_ACTIONS
    + SUPERVISEUR_OU_AGENT_AVEC_RESPONSABLE_OU_RECRUTEUR_ACTIONS
)


ACTIONS_RECRUTEMENT_MASQUEES = [
    PermissionAction.GET_RECRUTEMENT_ETAPES,
    PermissionAction.UPDATE_RECRUTEMENT_ETAPES,
    PermissionAction.INIT_RECRUTEMENT_ETAPES,
    PermissionAction.GET_RECRUTEMENT,
    PermissionAction.LIST_RECRUTEMENT_LOGS,
    PermissionAction.CHANGE_ETAPE_CANDIDATURES,
    PermissionAction.LIST_NOTES,
    PermissionAction.CREATE_NOTE,
    PermissionAction.UPDATE_NOTE,
    PermissionAction.DELETE_NOTE,
    PermissionAction.MANAGE_TAG_ON_APPLICATION,
    PermissionAction.MANAGE_TAG_ON_MEMBER,
    PermissionAction.GET_CANDIDATURE,
    PermissionAction.LIST_CANDIDATURE_LOGS,
    PermissionAction.UPDATE_MOTIF_REFUS,
    PermissionAction.LIST_DOCUMENTS,
    PermissionAction.READ_DOCUMENT,
    PermissionAction.LIST_CONVERSATIONS,
    PermissionAction.READ_CONVERSATION,
    PermissionAction.CREATE_CONVERSATION,
    PermissionAction.REPLY_CONVERSATION,
]

ACTIONS_REFUSEES_SI_LECTURE_PERMISE = [
    PermissionAction.CHANGE_ETAPE_CANDIDATURES,
    PermissionAction.MANAGE_TAG_ON_APPLICATION,
    PermissionAction.UPDATE_MOTIF_REFUS,
]


def _refus(
    action: PermissionAction,
    erreur: type[Exception],
    *,
    lecture_permise: bool = False,
) -> type[Exception]:
    if action in ACTIONS_REFUSEES_SI_LECTURE_PERMISE and lecture_permise:
        return erreur
    return OrganismeInaccessible if action in ACTIONS_RECRUTEMENT_MASQUEES else erreur


ConstruireUtilisateur = Callable[..., Utilisateur | UserModel]


@pytest.fixture(params=["utilisateur", "user_model"])
def utilisateur_de(request: pytest.FixtureRequest) -> ConstruireUtilisateur:
    def construire(
        entity_id: UUID, *, is_staff: bool = False
    ) -> Utilisateur | UserModel:
        if request.param == "user_model":
            return UserModel(username=entity_id, is_staff=is_staff)
        return UtilisateurFactory.create_entity(entity_id=entity_id, is_staff=is_staff)

    return construire


def _attach_recrutement_role(
    organisme, agent, role: AgentRecrutementRole, *, revoked: bool = False
):
    recrutement = RecrutementDjangoFactory(organisme=organisme)
    RecrutementAgentDjangoFactory(
        recrutement=recrutement,
        agent=agent,
        role=role.value,
        date_revocation=timezone.now() if revoked else None,
    )
    return recrutement


class TestActionsIntegrity:
    def test_every_agent_action_is_classified(self) -> None:
        actions_membre = frozenset(
            action
            for action, roles in _ROLES_REQUIS.items()
            if AgentOrganismeRole.AGENT in roles
        )

        assert actions_membre <= (
            _ROLES_RECRUTEMENT_REQUIS.keys()
            | _SANS_ROLE_RECRUTEMENT_REQUIS
            | _RESPONSABLE_D_UN_RECRUTEMENT_REQUIS
        )

    def test_all_actions_are_covered_only_once(self) -> None:
        cases = [
            STAFF_SEULEMENT_SANS_ORGANISME_ACTIONS,
            STAFF_SEULEMENT_AVEC_ORGANISME_ACTIONS,
            SUPERVISEUR_ET_STAFF_ACTIONS,
            SUPERVISEUR_OU_AGENT_RESPONSABLE_D_UN_RECRUTEMENT_ACTIONS,
            SUPERVISEUR_OU_AGENT_SANS_RECRUTEMENT_ACTIONS,
            SUPERVISEUR_OU_AGENT_AVEC_RECRUTEMENT_ACTIONS,
            SUPERVISEUR_OU_AGENT_AVEC_RESPONSABLE_ACTIONS,
            SUPERVISEUR_OU_AGENT_AVEC_RESPONSABLE_OU_RECRUTEUR_ACTIONS,
            SUPERVISEUR_SEUL_AVEC_RECRUTEMENT_ACTIONS,
        ]
        actions = [action for liste in cases for action in liste]

        assert len(actions) == len(PermissionAction)
        assert set(actions) == set(PermissionAction)


@pytest.mark.parametrize("action", SUPERVISEUR_ET_STAFF_ACTIONS)
class TestSuperviseurEtStaffActions:
    def test_superviseur_actions_allowed_superviseur_role(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR
        )

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
        )

        assert result == AgentOrganismeRole.SUPERVISEUR

    @pytest.mark.parametrize(
        "role",
        [AgentOrganismeRole.AGENT, None],
        ids=["membre_role", "no_organisme_role"],
    )
    def test_supreviseur_actions_reject_non_superviseur_role(
        self,
        utilisateur_de: ConstruireUtilisateur,
        action: PermissionAction,
        role: AgentOrganismeRole | None,
    ) -> None:
        if role is None:
            organisme = OrganismeDjangoFactory()
            demandeur_id = uuid4()
        else:
            agent, organisme = create_organisme_with_agent(role=role)
            demandeur_id = agent.utilisateur_id

        with pytest.raises(AccesOrganismeRefuse):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,  # type: ignore[arg-type]
                utilisateur=utilisateur_de(demandeur_id),
            )


@pytest.mark.parametrize("action", SUPERVISEUR_OU_AGENT_SANS_RECRUTEMENT_ACTIONS)
class TestSuperviseurOuAgentSansRecrutementActions:
    @pytest.mark.parametrize(
        "role", [AgentOrganismeRole.SUPERVISEUR, AgentOrganismeRole.AGENT]
    )
    def test_allow_superviseur_and_agent(
        self,
        utilisateur_de: ConstruireUtilisateur,
        action: PermissionAction,
        role: AgentOrganismeRole,
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=role)

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
        )

        assert result == role

    def test_reject_no_role(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        organisme = OrganismeDjangoFactory()

        with pytest.raises(AccesOrganismeRefuse):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,  # type: ignore[arg-type]
                utilisateur=utilisateur_de(uuid4()),
            )


REVOKED_LIAISON_CASES = [
    *[
        (action, AgentOrganismeRole.SUPERVISEUR)
        for action in SUPERVISEUR_ET_STAFF_ACTIONS
    ],
    *[
        (action, AgentOrganismeRole.AGENT)
        for action in SUPERVISEUR_OU_AGENT_SANS_RECRUTEMENT_ACTIONS
    ],
]


@pytest.mark.parametrize(("action", "role"), REVOKED_LIAISON_CASES)
def test_revoked_liaison_is_denied(
    utilisateur_de: ConstruireUtilisateur,
    action: PermissionAction,
    role: AgentOrganismeRole,
) -> None:
    organisme = OrganismeDjangoFactory()
    agent = OrganismeAgentDjangoFactory(
        organisme=organisme,
        role=role.value,
        date_revocation=timezone.now(),
    ).agent

    with pytest.raises(AccesOrganismeRefuse):
        PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,  # type: ignore[arg-type]
            utilisateur=utilisateur_de(agent.utilisateur_id),  # type: ignore[attr-defined]
        )


def test_revocation_is_scoped_to_organisme(
    utilisateur_de: ConstruireUtilisateur,
) -> None:
    organisme_a = OrganismeDjangoFactory()
    agent = OrganismeAgentDjangoFactory(
        organisme=organisme_a,
        role=AgentOrganismeRole.AGENT.value,
        date_revocation=timezone.now(),
    ).agent
    recrutement_a = _attach_recrutement_role(
        organisme_a, agent, AgentRecrutementRole.CONTRIBUTEUR
    )
    organisme_b = OrganismeDjangoFactory()
    OrganismeAgentDjangoFactory(
        organisme=organisme_b, agent=agent, role=AgentOrganismeRole.AGENT.value
    )
    recrutement_b = _attach_recrutement_role(
        organisme_b, agent, AgentRecrutementRole.CONTRIBUTEUR
    )

    result = PermissionService().authorize(
        action=PermissionAction.GET_RECRUTEMENT,
        organisme_id=organisme_b.id,  # type: ignore[arg-type]
        utilisateur=utilisateur_de(agent.utilisateur_id),  # type: ignore[attr-defined]
        recrutement_id=recrutement_b.pk,
    )

    assert result == AgentOrganismeRole.AGENT
    with pytest.raises(AccesOrganismeRefuse):
        PermissionService().authorize(
            action=PermissionAction.GET_RECRUTEMENT,
            organisme_id=organisme_a.id,  # type: ignore[arg-type]
            utilisateur=utilisateur_de(agent.utilisateur_id),  # type: ignore[attr-defined]
            recrutement_id=recrutement_a.pk,
        )


@pytest.mark.parametrize("action", SUPERVISEUR_OU_AGENT_AVEC_RECRUTEMENT_ACTIONS)
class TestSuperviseurOuAgentAvecRecrutementActions:
    @pytest.mark.parametrize("recrutement_role", list(AgentRecrutementRole))
    def test_agent_with_recrutement_role_is_allowed(
        self,
        utilisateur_de: ConstruireUtilisateur,
        action: PermissionAction,
        recrutement_role: AgentRecrutementRole,
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        recrutement = _attach_recrutement_role(organisme, agent, recrutement_role)

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
            recrutement_id=recrutement.pk,
        )

        assert result == AgentOrganismeRole.AGENT

    def test_superviseur_bypasses_recrutement_check(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR
        )

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
            recrutement_id=uuid4(),
        )

        assert result == AgentOrganismeRole.SUPERVISEUR

    def test_agent_without_recrutement_role_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)

        with pytest.raises(_refus(action, AccesRecrutementRefuse)):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
                recrutement_id=uuid4(),
            )

    def test_unprovided_recrutement_id_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)

        with pytest.raises(_refus(action, AccesRecrutementInconnu)):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
            )

    def test_agent_with_revoked_recrutement_role_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        recrutement = _attach_recrutement_role(
            organisme, agent, AgentRecrutementRole.RESPONSABLE, revoked=True
        )

        with pytest.raises(_refus(action, AccesRecrutementRefuse)):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
                recrutement_id=recrutement.pk,
            )


@pytest.mark.parametrize("action", SUPERVISEUR_OU_AGENT_AVEC_RESPONSABLE_ACTIONS)
class TestSuperviseurOuAgentAvecResponsableActions:
    def test_superviseur_bypasses_recrutement_check(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR
        )

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
            recrutement_id=uuid4(),
        )

        assert result == AgentOrganismeRole.SUPERVISEUR

    def test_agent_with_responsable_role_is_allowed(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        recrutement = _attach_recrutement_role(
            organisme, agent, AgentRecrutementRole.RESPONSABLE
        )

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
            recrutement_id=recrutement.pk,
        )

        assert result == AgentOrganismeRole.AGENT

    @pytest.mark.parametrize(
        "recrutement_role",
        [AgentRecrutementRole.RECRUTEUR, AgentRecrutementRole.CONTRIBUTEUR, None],
    )
    def test_agent_without_responsable_role_is_denied(
        self,
        utilisateur_de: ConstruireUtilisateur,
        action: PermissionAction,
        recrutement_role: AgentRecrutementRole | None,
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        if recrutement_role is None:
            recrutement_id = uuid4()
        else:
            recrutement_id = _attach_recrutement_role(
                organisme, agent, recrutement_role
            ).pk

        with pytest.raises(_refus(action, AccesRecrutementRefuse)):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
                recrutement_id=recrutement_id,
            )

    def test_unprovided_recrutement_id_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)

        with pytest.raises(_refus(action, AccesRecrutementInconnu)):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
            )

    def test_agent_with_revoked_responsable_role_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        recrutement = _attach_recrutement_role(
            organisme, agent, AgentRecrutementRole.RESPONSABLE, revoked=True
        )

        with pytest.raises(_refus(action, AccesRecrutementRefuse)):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
                recrutement_id=recrutement.pk,
            )


@pytest.mark.parametrize(
    "action", SUPERVISEUR_OU_AGENT_RESPONSABLE_D_UN_RECRUTEMENT_ACTIONS
)
class TestSuperviseurOuAgentResponsableDUnRecrutementActions:
    def test_superviseur_is_allowed(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR
        )

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
        )

        assert result == AgentOrganismeRole.SUPERVISEUR

    def test_agent_responsable_of_a_recrutement_is_allowed(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        _attach_recrutement_role(organisme, agent, AgentRecrutementRole.RESPONSABLE)

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
        )

        assert result == AgentOrganismeRole.AGENT

    @pytest.mark.parametrize(
        "recrutement_role",
        [AgentRecrutementRole.RECRUTEUR, AgentRecrutementRole.CONTRIBUTEUR, None],
    )
    def test_agent_not_responsable_is_denied(
        self,
        utilisateur_de: ConstruireUtilisateur,
        action: PermissionAction,
        recrutement_role: AgentRecrutementRole | None,
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        if recrutement_role is not None:
            _attach_recrutement_role(organisme, agent, recrutement_role)

        with pytest.raises(AccesOrganismeRefuse):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
            )

    def test_agent_responsable_in_another_organisme_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        autre_organisme = OrganismeDjangoFactory()
        _attach_recrutement_role(
            autre_organisme, agent, AgentRecrutementRole.RESPONSABLE
        )

        with pytest.raises(AccesOrganismeRefuse):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
            )

    def test_agent_with_revoked_responsable_role_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        _attach_recrutement_role(
            organisme, agent, AgentRecrutementRole.RESPONSABLE, revoked=True
        )

        with pytest.raises(AccesOrganismeRefuse):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
            )


@pytest.mark.parametrize(
    "action", SUPERVISEUR_OU_AGENT_AVEC_RESPONSABLE_OU_RECRUTEUR_ACTIONS
)
class TestSuperviseurOuAgentAvecResponsableOuRecruteurActions:
    def test_superviseur_bypasses_recrutement_check(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR
        )

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
            recrutement_id=uuid4(),
        )

        assert result == AgentOrganismeRole.SUPERVISEUR

    @pytest.mark.parametrize(
        "recrutement_role",
        [AgentRecrutementRole.RESPONSABLE, AgentRecrutementRole.RECRUTEUR],
    )
    def test_agent_with_responsable_or_recruteur_role_is_allowed(
        self,
        utilisateur_de: ConstruireUtilisateur,
        action: PermissionAction,
        recrutement_role: AgentRecrutementRole,
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        recrutement = _attach_recrutement_role(organisme, agent, recrutement_role)

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
            recrutement_id=recrutement.pk,
        )

        assert result == AgentOrganismeRole.AGENT

    @pytest.mark.parametrize(
        "recrutement_role", [AgentRecrutementRole.CONTRIBUTEUR, None]
    )
    def test_agent_without_responsable_or_recruteur_role_is_denied(
        self,
        utilisateur_de: ConstruireUtilisateur,
        action: PermissionAction,
        recrutement_role: AgentRecrutementRole | None,
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        if recrutement_role is None:
            recrutement_id = uuid4()
        else:
            recrutement_id = _attach_recrutement_role(
                organisme, agent, recrutement_role
            ).pk

        attendue = _refus(
            action,
            AccesRecrutementRefuse,
            lecture_permise=recrutement_role is not None,
        )
        with pytest.raises(attendue):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
                recrutement_id=recrutement_id,
            )

    def test_unprovided_recrutement_id_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)

        with pytest.raises(_refus(action, AccesRecrutementInconnu)):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
            )

    def test_agent_with_revoked_recruteur_role_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        recrutement = _attach_recrutement_role(
            organisme, agent, AgentRecrutementRole.RECRUTEUR, revoked=True
        )

        with pytest.raises(_refus(action, AccesRecrutementRefuse)):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id),
                recrutement_id=recrutement.pk,
            )


@pytest.mark.parametrize("action", RECRUTEMENT_ACTIONS)
def test_role_on_a_recrutement_does_not_grant_access_to_another_one(
    utilisateur_de: ConstruireUtilisateur, action: PermissionAction
) -> None:
    agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
    _attach_recrutement_role(organisme, agent, AgentRecrutementRole.RESPONSABLE)
    autre_recrutement = RecrutementDjangoFactory(organisme=organisme)

    with pytest.raises(_refus(action, AccesRecrutementRefuse)):
        PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,
            utilisateur=utilisateur_de(agent.utilisateur_id),
            recrutement_id=autre_recrutement.pk,  # type: ignore[attr-defined]
        )


class TestOrganismeExistenceGuard:
    def test_raises_when_organisme_not_found(
        self, utilisateur_de: ConstruireUtilisateur
    ) -> None:
        organisme_id = uuid4()

        with pytest.raises(OrganismeNexistePas):
            PermissionService().authorize(
                action=PermissionAction.GET_ORGANISME,
                organisme_id=organisme_id,
                utilisateur=utilisateur_de(uuid4()),
            )

    def test_organisme_guard_runs_before_staff_bypass_and_role_check(
        self, utilisateur_de: ConstruireUtilisateur
    ) -> None:
        organisme_id = uuid4()

        with pytest.raises(OrganismeNexistePas):
            PermissionService().authorize(
                action=PermissionAction.GET_ORGANISME,
                organisme_id=organisme_id,
                utilisateur=utilisateur_de(uuid4(), is_staff=True),
            )

    @pytest.mark.parametrize("is_staff", [False, True], ids=["superviseur", "staff"])
    def test_raises_when_organisme_supprime(
        self, utilisateur_de: ConstruireUtilisateur, is_staff: bool
    ) -> None:
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, supprime_le=timezone.now()
        )

        with pytest.raises(OrganismeNexistePas):
            PermissionService().authorize(
                action=PermissionAction.GET_ORGANISME,
                organisme_id=organisme.id,
                utilisateur=utilisateur_de(agent.utilisateur_id, is_staff=is_staff),
            )


@pytest.mark.parametrize("action", STAFF_SEULEMENT_SANS_ORGANISME_ACTIONS)
class TestStaffSeulementSansOrganismeActions:
    def test_staff_is_authorized(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        result = PermissionService().authorize(
            action=action,
            utilisateur=utilisateur_de(uuid4(), is_staff=True),
        )

        assert result is None


@pytest.mark.parametrize("action", STAFF_SEULEMENT_AVEC_ORGANISME_ACTIONS)
class TestStaffSeulementAvecOrganismeActions:
    def test_staff_is_authorized(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        organisme = OrganismeDjangoFactory()

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,  # type: ignore[arg-type]
            utilisateur=utilisateur_de(uuid4(), is_staff=True),
        )

        assert result is None

    def test_non_member_is_denied_as_inaccessible(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        organisme = OrganismeDjangoFactory()

        with pytest.raises(OrganismeInaccessible):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,  # type: ignore[arg-type]
                utilisateur=utilisateur_de(uuid4()),
            )

    def test_superviseur_non_staff_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR
        )

        with pytest.raises(OperationOrganismeRefusee):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme.id,  # type: ignore[arg-type]
                utilisateur=utilisateur_de(agent.utilisateur_id),  # type: ignore[attr-defined]
            )

    def test_organisme_check_runs_before_staff_check(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        organisme_id = uuid4()

        with pytest.raises(OrganismeNexistePas):
            PermissionService().authorize(
                action=action,
                organisme_id=organisme_id,
                utilisateur=utilisateur_de(uuid4(), is_staff=True),
            )


@pytest.mark.parametrize("action", SUPERVISEUR_ACTIONS)
class TestStaffActsAsSuperviseur:
    @pytest.mark.parametrize(
        "organisme_role",
        [None, AgentOrganismeRole.AGENT],
        ids=["no_organisme_role", "membre_role"],
    )
    def test_staff_gets_superviseur_role(
        self,
        utilisateur_de: ConstruireUtilisateur,
        action: PermissionAction,
        organisme_role: AgentOrganismeRole | None,
    ) -> None:
        if organisme_role is None:
            organisme = OrganismeDjangoFactory()
            demandeur_id = uuid4()
        else:
            agent, organisme = create_organisme_with_agent(role=organisme_role)
            demandeur_id = agent.utilisateur_id
        recrutement_id = (
            RecrutementDjangoFactory(organisme=organisme).pk  # type: ignore[attr-defined]
            if action in RECRUTEMENT_ACTIONS
            else None
        )

        result = PermissionService().authorize(
            action=action,
            organisme_id=organisme.id,  # type: ignore[arg-type]
            utilisateur=utilisateur_de(demandeur_id, is_staff=True),
            recrutement_id=recrutement_id,
        )

        assert result == AgentOrganismeRole.SUPERVISEUR

    def test_staff_without_organisme_id_is_denied(
        self, utilisateur_de: ConstruireUtilisateur, action: PermissionAction
    ) -> None:
        with pytest.raises(AccesOrganismeRefuse):
            PermissionService().authorize(
                action=action,
                utilisateur=utilisateur_de(uuid4(), is_staff=True),
            )


def test_superviseur_of_another_organisme_is_denied(
    utilisateur_de: ConstruireUtilisateur,
) -> None:
    agent, _ = create_organisme_with_agent(role=AgentOrganismeRole.SUPERVISEUR)
    organisme = OrganismeDjangoFactory()

    with pytest.raises(AccesOrganismeRefuse):
        PermissionService().authorize(
            action=PermissionAction.GET_ORGANISME,
            organisme_id=organisme.id,  # type: ignore[arg-type]
            utilisateur=utilisateur_de(agent.utilisateur_id),
        )


class TestAuthorizedActions:
    @pytest.mark.parametrize(
        ("is_staff", "expected"),
        [
            (False, []),
            (
                True,
                [
                    PermissionAction.CREATE_ORGANISME,
                    PermissionAction.LIST_ORGANISMES,
                    PermissionAction.UPDATE_ORGANISME,
                ],
            ),
        ],
        ids=["non_staff", "staff"],
    )
    def test_user_authorized_actions(self, is_staff, expected):
        assert (
            PermissionService().authorized_actions_user(UserModel(is_staff=is_staff))
            == expected
        )

    @pytest.mark.parametrize(
        ("is_staff", "expected"),
        [(False, []), (True, [PermissionAction.UPDATE_ORGANISME])],
        ids=["non_staff", "staff"],
    )
    def test_staff_authorized_actions_on_an_existing_organisme(
        self, is_staff, expected
    ):
        assert (
            PermissionService().authorized_actions_staff_organisme(
                UserModel(is_staff=is_staff)
            )
            == expected
        )

    def test_agent_gets_actions_without_target_recrutement(self):
        assert PermissionService().authorized_actions_organisme(
            AgentOrganismeRole.AGENT,
            utilisateur=UserModel(is_staff=False),
            organisme_id=uuid4(),
            organisme_ids_responsable={uuid4()},
        ) == [
            PermissionAction.LIST_RECRUTEMENTS,
            PermissionAction.GET_OFFRE,
            PermissionAction.LIST_OFFRES,
            PermissionAction.LIST_OFFRE_LOGS,
            PermissionAction.GET_MOTIFS_REFUS,
            PermissionAction.LIST_TAGS,
        ]

    def test_superviseur_gets_actions_without_target_recrutement(self):
        assert PermissionService().authorized_actions_organisme(
            AgentOrganismeRole.SUPERVISEUR,
            utilisateur=UserModel(is_staff=False),
            organisme_id=uuid4(),
            organisme_ids_responsable=set(),
        ) == sorted(
            SUPERVISEUR_ACTIONS_SANS_RECRUTEMENT, key=list(PermissionAction).index
        )

    def test_responsable_agent_also_gets_search_and_create_agent(self):
        organisme_id = uuid4()

        assert PermissionService().authorized_actions_organisme(
            AgentOrganismeRole.AGENT,
            utilisateur=UserModel(is_staff=False),
            organisme_id=organisme_id,
            organisme_ids_responsable={organisme_id},
        ) == [
            PermissionAction.LIST_RECRUTEMENTS,
            PermissionAction.GET_OFFRE,
            PermissionAction.LIST_OFFRES,
            PermissionAction.LIST_OFFRE_LOGS,
            PermissionAction.SEARCH_AGENT,
            PermissionAction.CREATE_AGENT,
            PermissionAction.GET_MOTIFS_REFUS,
            PermissionAction.LIST_TAGS,
        ]

    @pytest.mark.parametrize("is_responsable", [False, True])
    def test_staff_acts_as_superviseur(self, is_responsable):
        organisme_id = uuid4()

        assert PermissionService().authorized_actions_organisme(
            AgentOrganismeRole.AGENT,
            utilisateur=UserModel(is_staff=True),
            organisme_id=organisme_id,
            organisme_ids_responsable={organisme_id} if is_responsable else set(),
        ) == sorted(
            SUPERVISEUR_ACTIONS_SANS_RECRUTEMENT, key=list(PermissionAction).index
        )

    @pytest.mark.parametrize(
        ("role", "is_responsable"),
        [
            (AgentOrganismeRole.SUPERVISEUR, False),
            (AgentOrganismeRole.AGENT, False),
            (AgentOrganismeRole.AGENT, True),
        ],
    )
    def test_every_exposed_action_is_accepted_by_authorize(self, role, is_responsable):
        agent, organisme = create_organisme_with_agent(role=role)
        if is_responsable:
            _attach_recrutement_role(organisme, agent, AgentRecrutementRole.RESPONSABLE)

        for action in PermissionService().authorized_actions_organisme(
            role,
            utilisateur=agent.utilisateur,
            organisme_id=organisme.id,
            organisme_ids_responsable={organisme.id} if is_responsable else set(),
        ):
            PermissionService().authorize(
                action=action, utilisateur=agent.utilisateur, organisme_id=organisme.id
            )


RECRUTEUR_ACTIONS_RECRUTEMENT = [
    PermissionAction.GET_RECRUTEMENT,
    PermissionAction.LIST_RECRUTEMENT_LOGS,
    PermissionAction.GET_CANDIDATURE,
    PermissionAction.LIST_CANDIDATURE_LOGS,
    PermissionAction.CHANGE_ETAPE_CANDIDATURES,
    PermissionAction.UPDATE_MOTIF_REFUS,
    PermissionAction.READ_DOCUMENT,
    PermissionAction.LIST_DOCUMENTS,
    PermissionAction.LIST_NOTES,
    PermissionAction.CREATE_NOTE,
    PermissionAction.UPDATE_NOTE,
    PermissionAction.DELETE_NOTE,
    PermissionAction.LIST_CONVERSATIONS,
    PermissionAction.READ_CONVERSATION,
    PermissionAction.CREATE_CONVERSATION,
    PermissionAction.REPLY_CONVERSATION,
    PermissionAction.MANAGE_TAG_ON_APPLICATION,
]
CONTRIBUTEUR_ACTIONS_RECRUTEMENT = [
    PermissionAction.GET_RECRUTEMENT,
    PermissionAction.LIST_RECRUTEMENT_LOGS,
    PermissionAction.GET_CANDIDATURE,
    PermissionAction.LIST_CANDIDATURE_LOGS,
    PermissionAction.READ_DOCUMENT,
    PermissionAction.LIST_DOCUMENTS,
    PermissionAction.LIST_NOTES,
    PermissionAction.CREATE_NOTE,
    PermissionAction.UPDATE_NOTE,
    PermissionAction.DELETE_NOTE,
    PermissionAction.LIST_CONVERSATIONS,
    PermissionAction.READ_CONVERSATION,
    PermissionAction.CREATE_CONVERSATION,
    PermissionAction.REPLY_CONVERSATION,
]
RESPONSABLE_ACTIONS_RECRUTEMENT = [
    PermissionAction.GET_RECRUTEMENT,
    PermissionAction.LIST_RECRUTEMENT_LOGS,
    PermissionAction.GET_CANDIDATURE,
    PermissionAction.LIST_CANDIDATURE_LOGS,
    PermissionAction.CHANGE_ETAPE_CANDIDATURES,
    PermissionAction.UPDATE_MOTIF_REFUS,
    PermissionAction.GET_RECRUTEMENT_ETAPES,
    PermissionAction.UPDATE_RECRUTEMENT_ETAPES,
    PermissionAction.INIT_RECRUTEMENT_ETAPES,
    PermissionAction.LIST_RECRUTEMENT_AGENTS,
    PermissionAction.ADD_RECRUTEMENT_AGENT,
    PermissionAction.UPDATE_RECRUTEMENT_AGENT,
    PermissionAction.REVOKE_RECRUTEMENT_AGENT,
    PermissionAction.READ_DOCUMENT,
    PermissionAction.LIST_DOCUMENTS,
    PermissionAction.LIST_NOTES,
    PermissionAction.CREATE_NOTE,
    PermissionAction.UPDATE_NOTE,
    PermissionAction.DELETE_NOTE,
    PermissionAction.LIST_CONVERSATIONS,
    PermissionAction.READ_CONVERSATION,
    PermissionAction.CREATE_CONVERSATION,
    PermissionAction.REPLY_CONVERSATION,
    PermissionAction.MANAGE_TAG_ON_APPLICATION,
    PermissionAction.MANAGE_TAG_ON_MEMBER,
]

SUPERVISEUR_ACTIONS_RECRUTEMENT = [
    PermissionAction.GET_RECRUTEMENT,
    PermissionAction.LIST_RECRUTEMENT_LOGS,
    PermissionAction.GET_CANDIDATURE,
    PermissionAction.LIST_CANDIDATURE_LOGS,
    PermissionAction.CHANGE_ETAPE_CANDIDATURES,
    PermissionAction.UPDATE_MOTIF_REFUS,
    PermissionAction.GET_RECRUTEMENT_ETAPES,
    PermissionAction.UPDATE_RECRUTEMENT_ETAPES,
    PermissionAction.INIT_RECRUTEMENT_ETAPES,
    PermissionAction.LIST_RECRUTEMENT_AGENTS,
    PermissionAction.ADD_RECRUTEMENT_AGENT,
    PermissionAction.UPDATE_RECRUTEMENT_AGENT,
    PermissionAction.REVOKE_RECRUTEMENT_AGENT,
    PermissionAction.GRANT_RECRUTEMENT_RESPONSABLE,
    PermissionAction.READ_DOCUMENT,
    PermissionAction.LIST_DOCUMENTS,
    PermissionAction.LIST_NOTES,
    PermissionAction.CREATE_NOTE,
    PermissionAction.UPDATE_NOTE,
    PermissionAction.DELETE_NOTE,
    PermissionAction.LIST_CONVERSATIONS,
    PermissionAction.READ_CONVERSATION,
    PermissionAction.CREATE_CONVERSATION,
    PermissionAction.REPLY_CONVERSATION,
    PermissionAction.MANAGE_TAG_ON_APPLICATION,
    PermissionAction.MANAGE_TAG_ON_MEMBER,
]


class TestAuthorizedActionsRecrutement:
    @pytest.mark.parametrize(
        ("role", "recrutement_role", "expected"),
        [
            (AgentOrganismeRole.SUPERVISEUR, None, SUPERVISEUR_ACTIONS_RECRUTEMENT),
            (
                AgentOrganismeRole.SUPERVISEUR,
                AgentRecrutementRole.CONTRIBUTEUR,
                SUPERVISEUR_ACTIONS_RECRUTEMENT,
            ),
            (
                AgentOrganismeRole.AGENT,
                AgentRecrutementRole.RESPONSABLE,
                RESPONSABLE_ACTIONS_RECRUTEMENT,
            ),
            (
                AgentOrganismeRole.AGENT,
                AgentRecrutementRole.RECRUTEUR,
                RECRUTEUR_ACTIONS_RECRUTEMENT,
            ),
            (
                AgentOrganismeRole.AGENT,
                AgentRecrutementRole.CONTRIBUTEUR,
                CONTRIBUTEUR_ACTIONS_RECRUTEMENT,
            ),
            (AgentOrganismeRole.AGENT, None, []),
        ],
        ids=[
            "superviseur_sans_role",
            "superviseur_contributeur",
            "agent_responsable",
            "agent_recruteur",
            "agent_contributeur",
            "agent_sans_role",
        ],
    )
    def test_authorized_actions_recrutement(self, role, recrutement_role, expected):
        assert (
            PermissionService().authorized_actions_recrutement(
                role, recrutement_role=recrutement_role
            )
            == expected
        )

    @pytest.mark.parametrize(
        "role", [AgentOrganismeRole.SUPERVISEUR, AgentOrganismeRole.AGENT]
    )
    def test_grant_responsable_is_exposed_when_check_role_grantable_accepts_it(
        self, role
    ):
        exposee = (
            PermissionAction.GRANT_RECRUTEMENT_RESPONSABLE
            in PermissionService().authorized_actions_recrutement(
                role, recrutement_role=AgentRecrutementRole.RESPONSABLE
            )
        )

        try:
            PermissionService().check_role_grantable(
                demandeur_role=role, role=AgentRecrutementRole.RESPONSABLE.value
            )
            attribuable = True
        except RoleRecrutementNonAutorise:
            attribuable = False

        assert exposee is attribuable
        assert exposee is (role == AgentOrganismeRole.SUPERVISEUR)

    @pytest.mark.parametrize(
        "recrutement_role",
        [
            AgentRecrutementRole.RESPONSABLE,
            AgentRecrutementRole.RECRUTEUR,
            AgentRecrutementRole.CONTRIBUTEUR,
        ],
    )
    def test_actions_match_authorize(self, recrutement_role):
        agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        recrutement = _attach_recrutement_role(organisme, agent, recrutement_role)
        authorized = PermissionService().authorized_actions_recrutement(
            AgentOrganismeRole.AGENT, recrutement_role=recrutement_role
        )

        for action in RESPONSABLE_ACTIONS_RECRUTEMENT:
            call = PermissionService().authorize
            if action in authorized:
                call(
                    action=action,
                    utilisateur=agent.utilisateur,
                    organisme_id=organisme.id,
                    recrutement_id=recrutement.pk,
                )
            else:
                attendue = _refus(action, AccesRecrutementRefuse, lecture_permise=True)
                with pytest.raises(attendue):
                    call(
                        action=action,
                        utilisateur=agent.utilisateur,
                        organisme_id=organisme.id,
                        recrutement_id=recrutement.pk,
                    )


def test_search_agent_by_non_member_is_inaccessible() -> None:
    organisme = OrganismeDjangoFactory()

    with pytest.raises(OrganismeInaccessible):
        PermissionService().authorize(
            action=PermissionAction.SEARCH_AGENT,
            organisme_id=organisme.id,  # type: ignore[arg-type]
            utilisateur=UserModel(username=uuid4()),
        )


def test_search_agent_by_agent_not_responsable_is_inaccessible() -> None:
    agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)

    with pytest.raises(OrganismeInaccessible):
        PermissionService().authorize(
            action=PermissionAction.SEARCH_AGENT,
            organisme_id=organisme.id,  # type: ignore[arg-type]
            utilisateur=agent.utilisateur,  # type: ignore[attr-defined]
        )


def test_create_agent_by_agent_not_responsable_stays_forbidden() -> None:
    agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)

    with pytest.raises(AccesOrganismeRefuse) as exc_info:
        PermissionService().authorize(
            action=PermissionAction.CREATE_AGENT,
            organisme_id=organisme.id,  # type: ignore[arg-type]
            utilisateur=agent.utilisateur,  # type: ignore[attr-defined]
        )

    assert not isinstance(exc_info.value, OrganismeInaccessible)


class TestCheckNotOwnOrganismeRole:
    def test_refuses_an_agent_targeting_his_own_role(self) -> None:
        agent_id = uuid4()

        with pytest.raises(RoleOrganismePropreNonModifiable):
            PermissionService().check_not_own_organisme_role(
                utilisateur=UserModel(username=agent_id), agent_id=agent_id
            )

    def test_accepts_an_agent_targeting_another_agent(self) -> None:
        PermissionService().check_not_own_organisme_role(
            utilisateur=UserModel(username=uuid4()), agent_id=uuid4()
        )

    def test_accepts_staff_targeting_his_own_role(self) -> None:
        agent_id = uuid4()

        PermissionService().check_not_own_organisme_role(
            utilisateur=UserModel(username=agent_id, is_staff=True), agent_id=agent_id
        )
