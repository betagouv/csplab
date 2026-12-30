from uuid import uuid4

import pytest
from referentiel.value_objects.source_type import SourceType

from application.recruteur.context_services.authorized_actions import (
    authorized_actions_of_etapes,
    authorized_actions_of_offre,
    authorized_actions_of_organisme,
    set_offre_actions,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.value_objects.categorie_etapes_recrutement import (
    CategorieEtapeRecrutement as Categorie,
)
from domain.recruteur.value_objects.roles import (
    AgentOffreRole,
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.referentiel.models.offer import OfferStatus
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
    create_organisme_with_agent,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)

ACTIONS_DU_RESPONSABLE = {"search_agent", "create_agent"}
ACTION = PermissionAction.UPDATE_ORGANISME_STEPS


def _actions_of_agent(organisme_ids_responsable, organisme_id):
    return set(
        authorized_actions_of_organisme(
            AgentOrganismeRole.AGENT,
            organisme_id,
            utilisateur=UtilisateurDjangoFactory.build(),
            organisme_ids_responsable=organisme_ids_responsable,
        )
    )


def test_agent_responsable_of_a_recrutement_gets_the_responsable_actions():
    organisme_id = uuid4()

    actions = _actions_of_agent({organisme_id}, organisme_id)

    assert ACTIONS_DU_RESPONSABLE <= actions


def test_agent_not_responsable_does_not_get_the_responsable_actions():
    actions = _actions_of_agent(frozenset(), uuid4())

    assert not ACTIONS_DU_RESPONSABLE & actions


@pytest.fixture
def organisme(db):
    return OrganismeDjangoFactory()


@pytest.fixture
def staff():
    return UtilisateurDjangoFactory(is_staff=True)


@pytest.mark.parametrize("nb_en_cours", [1, 3])
def test_without_the_right_to_modify_no_etape_has_actions(organisme, nb_en_cours):
    categories = [
        Categorie.ENTREE,
        *[Categorie.EN_COURS] * nb_en_cours,
        Categorie.REFUS,
        Categorie.ACCEPTE,
    ]

    assert authorized_actions_of_etapes(
        categories,
        action=ACTION,
        organisme_id=organisme.id,
        utilisateur=UtilisateurDjangoFactory(),
    ) == [[] for _ in categories]


def test_an_etape_with_candidatures_cannot_be_deleted(organisme, staff):
    categories = [Categorie.ENTREE, Categorie.EN_COURS, Categorie.EN_COURS]

    actions = authorized_actions_of_etapes(
        categories,
        action=ACTION,
        organisme_id=organisme.id,
        utilisateur=staff,
        nb_candidatures=[0, 3, 0],
    )

    assert "delete_etape" not in actions[1]
    assert "delete_etape" in actions[2]


@pytest.mark.parametrize(
    "recrutement_role",
    [AgentRecrutementRole.RECRUTEUR, AgentRecrutementRole.CONTRIBUTEUR],
)
def test_agent_with_a_lower_recrutement_role_has_no_etape_actions(db, recrutement_role):
    utilisateur = UtilisateurDjangoFactory()
    agent, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.AGENT, utilisateur=utilisateur
    )
    recrutement = RecrutementDjangoFactory(
        organisme=organisme,
        etapes=[],
        agent_link__agent=agent,
        agent_link__role=recrutement_role.value,
    )

    actions = authorized_actions_of_etapes(
        [Categorie.ENTREE, Categorie.EN_COURS],
        action=PermissionAction.UPDATE_RECRUTEMENT_ETAPES,
        organisme_id=organisme.id,
        recrutement_id=recrutement.pk,
        utilisateur=utilisateur,
    )

    assert actions == [[], []]


LECTEUR = AgentOffreRole.LECTEUR
REDACTEUR = AgentOffreRole.REDACTEUR
PUBLICATEUR = AgentOffreRole.PUBLICATEUR


@pytest.mark.parametrize(
    "status,offre_role,expected",
    [
        (OfferStatus.DRAFT, LECTEUR, "consulter"),
        (OfferStatus.DRAFT, REDACTEUR, "consulter modifier dupliquer"),
        (OfferStatus.DRAFT, PUBLICATEUR, "consulter modifier dupliquer publier"),
        (OfferStatus.PUBLISHED, LECTEUR, "consulter"),
        (OfferStatus.PUBLISHED, REDACTEUR, "consulter dupliquer"),
        (
            OfferStatus.PUBLISHED,
            PUBLICATEUR,
            "consulter dupliquer modifier mettre_en_pause prolonger",
        ),
        (OfferStatus.UNPUBLISHED, LECTEUR, "consulter"),
        (OfferStatus.UNPUBLISHED, REDACTEUR, "consulter dupliquer"),
        (
            OfferStatus.UNPUBLISHED,
            PUBLICATEUR,
            "consulter dupliquer modifier remettre_en_ligne",
        ),
        (OfferStatus.ARCHIVED, LECTEUR, "consulter"),
        (OfferStatus.ARCHIVED, REDACTEUR, "consulter dupliquer"),
        (OfferStatus.ARCHIVED, PUBLICATEUR, "consulter dupliquer"),
    ],
)
def test_offre_actions_by_status_and_offre_role(status, offre_role, expected):
    actions = authorized_actions_of_offre(
        status, offre_role, uploaded=False, gestion_ats=False
    )

    assert actions == expected.split()


def test_without_an_organisme_link_an_offre_is_read_only(organisme):
    offre = OfferDjangoFactory(organisme=organisme, source__type=SourceType.ATS)

    [result] = set_offre_actions(
        [offre], organisme_id=organisme.id, utilisateur=UtilisateurDjangoFactory()
    )

    assert result.offre_actions == ["consulter"]


@pytest.mark.parametrize("gestion_ats", [False, None])
@pytest.mark.parametrize("status", OfferStatus)
def test_an_uploaded_offre_is_read_only_without_gestion_ats(status, gestion_ats):
    actions = authorized_actions_of_offre(
        status, PUBLICATEUR, uploaded=True, gestion_ats=gestion_ats
    )

    assert actions == ["consulter"]


@pytest.mark.parametrize(
    "status,offre_role,expected",
    [
        (
            OfferStatus.PUBLISHED,
            PUBLICATEUR,
            "consulter modifier mettre_en_pause prolonger",
        ),
        (
            OfferStatus.UNPUBLISHED,
            PUBLICATEUR,
            "consulter modifier remettre_en_ligne",
        ),
        (OfferStatus.ARCHIVED, PUBLICATEUR, "consulter"),
        (OfferStatus.PUBLISHED, REDACTEUR, "consulter"),
    ],
)
def test_an_uploaded_offre_managed_in_the_ats(status, offre_role, expected):
    actions = authorized_actions_of_offre(
        status, offre_role, uploaded=True, gestion_ats=True
    )

    assert actions == expected.split()
