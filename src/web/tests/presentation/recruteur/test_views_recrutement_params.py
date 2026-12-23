from functools import partial
from uuid import UUID, uuid4

import pytest
from django.urls import reverse
from django.utils import timezone
from faker import Faker
from rest_framework import status

from application.recruteur.errors.application_errors_recruteur import (
    RecrutementEtapeIncoherents,
)
from domain.commons.errors.organisme_errors import OrganismeNexistePas
from domain.identite.errors.organisme_permission_errors import (
    AccesOrganismeRefuse,
    AccesRecrutementRefuse,
)
from domain.recruteur.errors.organisme_recruteur_errors import (
    ConfigurationEtapesInvalide,
)
from domain.recruteur.errors.recrutement_errors import (
    RecrutementInexistant,
    SupressionEtapeImpossible,
)
from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.commons.enums import AuditAction
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.models.etape import EtapeModel
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    create_organisme_with_agent,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    EtapeDjangoFactory,
    RecrutementDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)

fake = Faker()

ORGANISME_UUID = fake.uuid4()

# UUID du recrutement statique défini dans views.py
RECRUTEMENT_UUID = "aaaaaaaa-0001-0001-0001-000000000001"

RECRUTEMENT_ETAPES_URL = reverse(
    "recruteur:organisme_recrutement_etapes",
    kwargs={"organisme_uuid": ORGANISME_UUID, "recrutement_uuid": RECRUTEMENT_UUID},
)
RECRUTEMENT_ETAPES_INIT_URL = reverse(
    "recruteur:organisme_recrutement_etapes_init",
    kwargs={"organisme_uuid": ORGANISME_UUID, "recrutement_uuid": RECRUTEMENT_UUID},
)

RECRUTEMENT_LISTE_URL = reverse(
    "recruteur:organisme_recrutement_liste",
    kwargs={"organisme_uuid": ORGANISME_UUID, "recrutement_uuid": RECRUTEMENT_UUID},
)

ETAPE_UUID = "aaaaaaaa-0002-0002-0002-000000000002"


def _etapes_payload(etapes) -> list[dict]:
    return [
        {"uuid": str(e.entity_id), "nom": e.nom, "categorie": e.categorie.name}
        for e in etapes
    ]


class TestRecrutementEtapeView:
    def test_anonymous_access_is_unauthorized_on_get(self, api_client):
        response = api_client.get(RECRUTEMENT_ETAPES_URL)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_anonymous_access_is_unauthorized_on_patch(self, api_client):
        response = api_client.patch(RECRUTEMENT_ETAPES_URL, data=[], format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_patch_requires_valid_body(self, authenticated_client):
        response = authenticated_client.patch(
            RECRUTEMENT_ETAPES_URL,
            data=[{"nom": "Réception"}],
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST


def _etapes_url(organisme_id, recrutement_id):
    return reverse(
        "recruteur:organisme_recrutement_etapes",
        kwargs={"organisme_uuid": organisme_id, "recrutement_uuid": recrutement_id},
    )


def _init_url(organisme_id, recrutement_id):
    return reverse(
        "recruteur:organisme_recrutement_etapes_init",
        kwargs={"organisme_uuid": organisme_id, "recrutement_uuid": recrutement_id},
    )


def _recrutement_with_etapes(organisme, **kwargs):
    recrutement = RecrutementDjangoFactory(organisme=organisme, etapes=[], **kwargs)
    reception = EtapeDjangoFactory(
        recrutement=recrutement, nom="Réception", categorie="entree"
    )
    entretien = EtapeDjangoFactory(
        recrutement=recrutement, nom="Entretien", categorie="en_cours"
    )
    refus = EtapeDjangoFactory(recrutement=recrutement, nom="Refus", categorie="refus")
    recrutement.ordre_etapes = [str(e.id) for e in (reception, entretien, refus)]
    recrutement.save(update_fields=["ordre_etapes"])
    return recrutement, reception, entretien, refus


def _superviseur_recrutement(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
    )
    return organisme, *_recrutement_with_etapes(organisme)


class TestGetRecrutementEtapesView:
    def test_superviseur_gets_etapes_in_ordre(self, authenticated_client, test_user):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [
            {
                "uuid": str(reception.id),
                "nom": "Réception",
                "categorie": "ENTREE",
                "motif_refus_required": False,
                "etape_actions": ["rename_etape", "insert_etape_after"],
            },
            {
                "uuid": str(entretien.id),
                "nom": "Entretien",
                "categorie": "EN_COURS",
                "motif_refus_required": False,
                "etape_actions": [
                    "rename_etape",
                    "move_etape",
                    "insert_etape_before",
                    "insert_etape_after",
                ],
            },
            {
                "uuid": str(refus.id),
                "nom": "Refus",
                "categorie": "REFUS",
                "motif_refus_required": True,
                "etape_actions": ["rename_etape", "insert_etape_before"],
            },
        ]

    def test_etapes_follow_ordre_etapes(self, authenticated_client, test_user):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        recrutement.ordre_etapes = [str(e.id) for e in (refus, reception, entretien)]
        recrutement.save(update_fields=["ordre_etapes"])

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert [e["uuid"] for e in response.json()] == [
            str(refus.id),
            str(reception.id),
            str(entretien.id),
        ]

    def test_etape_missing_from_ordre_etapes_is_excluded(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        recrutement.ordre_etapes = [str(reception.id), str(refus.id)]
        recrutement.save(update_fields=["ordre_etapes"])

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert [e["uuid"] for e in response.json()] == [
            str(reception.id),
            str(refus.id),
        ]

    def test_agent_responsable_gets_etapes(self, authenticated_client, test_user):
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT, utilisateur=test_user
        )
        recrutement, reception, entretien, refus = _recrutement_with_etapes(
            organisme,
            agent_link__agent=agent,
            agent_link__role=AgentRecrutementRole.RESPONSABLE.value,
        )

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [e["uuid"] for e in response.json()] == [
            str(reception.id),
            str(entretien.id),
            str(refus.id),
        ]

    def test_staff_without_liaison_gets_etapes(self, api_client):
        api_client.force_login(UtilisateurDjangoFactory(is_staff=True))
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            UtilisateurDjangoFactory()
        )

        response = api_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [e["uuid"] for e in response.json()] == [
            str(reception.id),
            str(entretien.id),
            str(refus.id),
        ]

    @pytest.mark.parametrize(
        "recrutement_role",
        [AgentRecrutementRole.RECRUTEUR, AgentRecrutementRole.CONTRIBUTEUR],
    )
    def test_agent_with_lower_recrutement_role_is_forbidden(
        self, authenticated_client, test_user, recrutement_role
    ):
        agent, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT, utilisateur=test_user
        )
        recrutement, *_ = _recrutement_with_etapes(
            organisme, agent_link__agent=agent, agent_link__role=recrutement_role.value
        )

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == {
            "error": AccesRecrutementRefuse(recrutement.pk).message
        }

    def test_agent_without_recrutement_role_is_forbidden(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT, utilisateur=test_user
        )
        recrutement, *_ = _recrutement_with_etapes(organisme)

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == {
            "error": AccesRecrutementRefuse(recrutement.pk).message
        }

    def test_superviseur_of_another_organisme_is_forbidden(
        self, authenticated_client, test_user
    ):
        create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        _, autre_organisme = create_organisme_with_agent()
        recrutement, *_ = _recrutement_with_etapes(autre_organisme)

        response = authenticated_client.get(
            _etapes_url(autre_organisme.id, recrutement.pk)
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == {
            "error": AccesOrganismeRefuse(autre_organisme.id).message
        }

    def test_non_member_is_forbidden_before_recrutement_lookup(
        self, authenticated_client
    ):
        _, organisme = create_organisme_with_agent()

        response = authenticated_client.get(_etapes_url(organisme.id, uuid4()))

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == {"error": AccesOrganismeRefuse(organisme.id).message}

    def test_unknown_organisme_returns_404(self, authenticated_client):
        organisme_id = uuid4()

        response = authenticated_client.get(_etapes_url(organisme_id, uuid4()))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {
            "error": OrganismeNexistePas(str(organisme_id)).message
        }

    def test_unknown_recrutement_returns_404(self, authenticated_client, test_user):
        organisme, *_ = _superviseur_recrutement(test_user)
        recrutement_id = uuid4()

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement_id))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {
            "error": RecrutementInexistant(recrutement_id).message
        }

    def test_recrutement_of_supprime_organisme_returns_404(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, *_ = _superviseur_recrutement(test_user)
        organisme.supprime_le = timezone.now()
        organisme.save(update_fields=["supprime_le"])

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {
            "error": OrganismeNexistePas(str(organisme.id)).message
        }

    def test_recrutement_of_another_supprime_organisme_returns_404(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        _, autre_organisme = create_organisme_with_agent(supprime_le=timezone.now())
        recrutement, *_ = _recrutement_with_etapes(autre_organisme)

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {
            "error": RecrutementInexistant(recrutement.pk).message
        }

    def test_recrutement_of_another_organisme_returns_404(
        self, authenticated_client, test_user
    ):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
        )
        _, autre_organisme = create_organisme_with_agent()
        recrutement, *_ = _recrutement_with_etapes(autre_organisme)

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {
            "error": RecrutementInexistant(recrutement.pk).message
        }


class TestRecrutementEtapeViewDbVerified:
    def test_patch_persists_the_etapes(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )
        offer = OfferDjangoFactory(id=UUID(RECRUTEMENT_UUID))
        RecrutementDjangoFactory(organisme=organisme, offre=offer)
        payload = [
            {"nom": "Réception", "categorie": "ENTREE"},
            {"nom": "Entretien", "categorie": "EN_COURS"},
            {"nom": "Refus", "categorie": "REFUS"},
            {"nom": "Recrutement", "categorie": "ACCEPTE"},
        ]

        response = authenticated_client.patch(
            RECRUTEMENT_ETAPES_URL, data=payload, format="json"
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert [{"nom": e["nom"], "categorie": e["categorie"]} for e in data] == payload

        recrutement_model = RecrutementModel.objects.get(
            offre_id=UUID(RECRUTEMENT_UUID)
        )
        etapes_par_id = {str(e.id): e.nom for e in recrutement_model.etapes.all()}
        assert [etapes_par_id[i] for i in recrutement_model.ordre_etapes] == [
            e["nom"] for e in payload
        ]

    def test_liste_reflects_the_patched_etapes(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.SUPERVISEUR,
            utilisateur=test_user,
            id=UUID(ORGANISME_UUID),
        )
        offer = OfferDjangoFactory(id=UUID(RECRUTEMENT_UUID))
        RecrutementDjangoFactory(organisme=organisme, offre=offer)
        payload = [
            {"nom": "Réception", "categorie": "ENTREE"},
            {"nom": "Entretien", "categorie": "EN_COURS"},
            {"nom": "Refus", "categorie": "REFUS"},
            {"nom": "Recrutement", "categorie": "ACCEPTE"},
        ]
        authenticated_client.patch(RECRUTEMENT_ETAPES_URL, data=payload, format="json")

        response = authenticated_client.get(RECRUTEMENT_LISTE_URL)

        assert response.status_code == status.HTTP_200_OK
        assert [e["nom"] for e in response.json()["etapes"]] == [
            e["nom"] for e in payload
        ]


def _avec_etapes_organisme(organisme):
    organisme.etapes = [
        {"entity_id": str(uuid4()), "categorie": "entree", "nom": "Accueil"},
        {"entity_id": str(uuid4()), "categorie": "accepte", "nom": "Recrutement"},
    ]
    organisme.save(update_fields=["etapes"])
    return organisme


def _superviseur(test_user):
    organisme, recrutement, *anciennes_etapes = _superviseur_recrutement(test_user)
    return organisme, recrutement, anciennes_etapes


def _agent_responsable(test_user):
    agent, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.AGENT, utilisateur=test_user
    )
    recrutement, *anciennes_etapes = _recrutement_with_etapes(
        organisme,
        agent_link__agent=agent,
        agent_link__role=AgentRecrutementRole.RESPONSABLE.value,
    )
    return organisme, recrutement, anciennes_etapes


def _staff_without_liaison(test_user):
    test_user.is_staff = True
    test_user.save(update_fields=["is_staff"])
    return _superviseur(UtilisateurDjangoFactory())


def _agent_with_recrutement_role(recrutement_role, test_user):
    agent, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.AGENT, utilisateur=test_user
    )
    recrutement, *_ = _recrutement_with_etapes(
        organisme, agent_link__agent=agent, agent_link__role=recrutement_role.value
    )
    return organisme.id, recrutement.pk, AccesRecrutementRefuse(recrutement.pk)


EN_COURS_ACTIONS = [
    "rename_etape",
    "move_etape",
    "delete_etape",
    "insert_etape_before",
    "insert_etape_after",
]


class TestGetRecrutementEtapesActions:
    @pytest.mark.parametrize(
        "arrange",
        [
            pytest.param(_superviseur, id="superviseur"),
            pytest.param(_agent_responsable, id="agent_responsable"),
            pytest.param(_staff_without_liaison, id="staff"),
        ],
    )
    def test_each_role_gets_the_etape_actions_by_categorie(
        self, authenticated_client, test_user, arrange
    ):
        organisme, recrutement, (reception, entretien, refus) = arrange(test_user)
        second = _avec_second_entretien(recrutement, reception, entretien, refus)
        accepte = EtapeDjangoFactory(
            recrutement=recrutement, nom="Recrutement", categorie="accepte"
        )
        recrutement.ordre_etapes = [
            str(e.id) for e in (reception, entretien, second, refus, accepte)
        ]
        recrutement.save(update_fields=["ordre_etapes"])

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_200_OK
        assert [e["etape_actions"] for e in response.json()] == [
            ["rename_etape", "insert_etape_after"],
            EN_COURS_ACTIONS,
            EN_COURS_ACTIONS,
            ["rename_etape", "insert_etape_before"],
            ["rename_etape"],
        ]

    def test_etape_with_candidatures_has_no_delete_etape(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        second = _avec_second_entretien(recrutement, reception, entretien, refus)
        CandidatureDjangoFactory(etape=second)

        response = authenticated_client.get(_etapes_url(organisme.id, recrutement.pk))

        actions = {e["nom"]: e["etape_actions"] for e in response.json()}
        assert "delete_etape" not in actions["Second"]
        assert "delete_etape" in actions["Entretien"]


def _agent_without_recrutement_role(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.AGENT, utilisateur=test_user
    )
    recrutement, *_ = _recrutement_with_etapes(organisme)
    return organisme.id, recrutement.pk, AccesRecrutementRefuse(recrutement.pk)


def _agent_on_unknown_recrutement(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.AGENT, utilisateur=test_user
    )
    recrutement_id = uuid4()
    return organisme.id, recrutement_id, AccesRecrutementRefuse(recrutement_id)


def _agent_on_another_organisme(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.AGENT, utilisateur=test_user
    )
    _, autre_organisme = create_organisme_with_agent()
    recrutement, *_ = _recrutement_with_etapes(autre_organisme)
    return organisme.id, recrutement.pk, AccesRecrutementRefuse(recrutement.pk)


def _superviseur_of_another_organisme(test_user):
    create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
    )
    _, autre_organisme = create_organisme_with_agent()
    recrutement, *_ = _recrutement_with_etapes(autre_organisme)
    return autre_organisme.id, recrutement.pk, AccesOrganismeRefuse(autre_organisme.id)


def _non_member(test_user):
    _, organisme = create_organisme_with_agent()
    return organisme.id, uuid4(), AccesOrganismeRefuse(organisme.id)


def _non_member_on_another_organisme(test_user):
    _, organisme = create_organisme_with_agent()
    _, autre_organisme = create_organisme_with_agent()
    recrutement, *_ = _recrutement_with_etapes(autre_organisme)
    return organisme.id, recrutement.pk, AccesOrganismeRefuse(organisme.id)


def _unknown_organisme(test_user):
    organisme_id = uuid4()
    return organisme_id, uuid4(), OrganismeNexistePas(str(organisme_id))


def _unknown_recrutement(test_user):
    organisme, *_ = _superviseur_recrutement(test_user)
    recrutement_id = uuid4()
    return organisme.id, recrutement_id, RecrutementInexistant(recrutement_id)


def _recrutement_of_supprime_organisme(test_user):
    organisme, recrutement, *_ = _superviseur_recrutement(test_user)
    organisme.supprime_le = timezone.now()
    organisme.save(update_fields=["supprime_le"])
    return organisme.id, recrutement.pk, OrganismeNexistePas(str(organisme.id))


def _recrutement_of_another_supprime_organisme(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
    )
    _, autre_organisme = create_organisme_with_agent(supprime_le=timezone.now())
    recrutement, *_ = _recrutement_with_etapes(autre_organisme)
    return organisme.id, recrutement.pk, RecrutementInexistant(recrutement.pk)


def _recrutement_of_another_organisme(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
    )
    _, autre_organisme = create_organisme_with_agent()
    recrutement, *_ = _recrutement_with_etapes(autre_organisme)
    return organisme.id, recrutement.pk, RecrutementInexistant(recrutement.pk)


FORBIDDEN_ARRANGES = [
    pytest.param(
        partial(_agent_with_recrutement_role, AgentRecrutementRole.RECRUTEUR),
        id="recruteur",
    ),
    pytest.param(
        partial(_agent_with_recrutement_role, AgentRecrutementRole.CONTRIBUTEUR),
        id="contributeur",
    ),
    pytest.param(_agent_without_recrutement_role, id="agent_without_recrutement_role"),
    pytest.param(_agent_on_unknown_recrutement, id="agent_on_unknown_recrutement"),
    pytest.param(_agent_on_another_organisme, id="agent_on_another_organisme"),
    pytest.param(
        _superviseur_of_another_organisme,
        id="superviseur_of_another_organisme",
    ),
    pytest.param(_non_member, id="non_member"),
    pytest.param(
        _non_member_on_another_organisme,
        id="non_member_on_another_organisme",
    ),
]

NOT_FOUND_ARRANGES = [
    pytest.param(_unknown_organisme, id="unknown_organisme"),
    pytest.param(_unknown_recrutement, id="unknown_recrutement"),
    pytest.param(
        _recrutement_of_supprime_organisme,
        id="recrutement_of_supprime_organisme",
    ),
    pytest.param(
        _recrutement_of_another_supprime_organisme,
        id="recrutement_of_another_supprime_organisme",
    ),
    pytest.param(
        _recrutement_of_another_organisme,
        id="recrutement_of_another_organisme",
    ),
]


class TestInitRecrutementEtapeView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.post(RECRUTEMENT_ETAPES_INIT_URL)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.parametrize(
        "arrange",
        [
            pytest.param(_superviseur, id="superviseur"),
            pytest.param(_agent_responsable, id="agent_responsable"),
            pytest.param(_staff_without_liaison, id="staff_without_liaison"),
        ],
    )
    def test_resets_etapes(self, authenticated_client, test_user, arrange):
        organisme, recrutement, anciennes_etapes = arrange(test_user)
        _avec_etapes_organisme(organisme)
        updated_at_avant = recrutement.updated_at

        response = authenticated_client.post(_init_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert [(e["nom"], e["categorie"]) for e in data] == [
            ("Accueil", "ENTREE"),
            ("Recrutement", "ACCEPTE"),
        ]
        assert [e["etape_actions"] for e in data] == [
            ["rename_etape", "insert_etape_after"],
            ["rename_etape"],
        ]
        recrutement.refresh_from_db()
        assert recrutement.ordre_etapes == [e["uuid"] for e in data]
        assert sorted(str(e.id) for e in recrutement.etapes.all()) == sorted(
            e["uuid"] for e in data
        )
        assert not EtapeModel.objects.filter(
            id__in=[e.id for e in anciennes_etapes]
        ).exists()
        assert recrutement.updated_at > updated_at_avant

    @pytest.mark.parametrize("arrange", FORBIDDEN_ARRANGES)
    def test_is_forbidden(self, authenticated_client, test_user, arrange):
        organisme_id, recrutement_id, erreur = arrange(test_user)

        response = authenticated_client.post(_init_url(organisme_id, recrutement_id))

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == {"error": erreur.message}

    @pytest.mark.parametrize("arrange", NOT_FOUND_ARRANGES)
    def test_returns_404(self, authenticated_client, test_user, arrange):
        organisme_id, recrutement_id, erreur = arrange(test_user)

        response = authenticated_client.post(_init_url(organisme_id, recrutement_id))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {"error": erreur.message}

    def test_etape_with_candidatures_is_a_bad_request(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        _avec_etapes_organisme(organisme)
        CandidatureDjangoFactory(etape=entretien)
        CandidatureDjangoFactory(etape=entretien)
        ordre_avant = recrutement.ordre_etapes

        response = authenticated_client.post(_init_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json() == {
            "error": SupressionEtapeImpossible(entretien.id, 2).message
        }
        recrutement.refresh_from_db()
        assert recrutement.ordre_etapes == ordre_avant
        assert sorted(e.id for e in recrutement.etapes.all()) == sorted(
            [reception.id, entretien.id, refus.id]
        )

    def test_etape_missing_from_ordre_etapes_is_kept(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, *_ = _superviseur_recrutement(test_user)
        _avec_etapes_organisme(organisme)
        orpheline = EtapeDjangoFactory(
            recrutement=recrutement, nom="Orpheline", categorie="en_cours"
        )

        response = authenticated_client.post(_init_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_201_CREATED
        assert EtapeModel.objects.filter(id=orpheline.id).exists()
        assert str(orpheline.id) not in [e["uuid"] for e in response.json()]

    def test_organisme_without_etapes_leaves_recrutement_empty(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, *_ = _superviseur_recrutement(test_user)
        organisme.etapes = None
        organisme.save(update_fields=["etapes"])

        response = authenticated_client.post(_init_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json() == []
        recrutement.refresh_from_db()
        assert recrutement.ordre_etapes == []
        assert not recrutement.etapes.exists()

    def test_unknown_organisme_categorie_rolls_back(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        organisme.etapes = [
            {"entity_id": str(uuid4()), "categorie": "inconnue", "nom": "Accueil"},
        ]
        organisme.save(update_fields=["etapes"])
        ordre_avant = recrutement.ordre_etapes

        response = authenticated_client.post(_init_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.json() == {"error": "Unexpected error"}
        recrutement.refresh_from_db()
        assert recrutement.ordre_etapes == ordre_avant
        assert sorted(e.id for e in recrutement.etapes.all()) == sorted(
            [reception.id, entretien.id, refus.id]
        )
        assert not AuditLogModel.objects.exists()

    def test_post_logs_deleted_added_and_reinitialized(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        _avec_etapes_organisme(organisme)

        response = authenticated_client.post(_init_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_201_CREATED
        entries = AuditLogModel.objects.values_list(
            "object_type",
            "object_id",
            "action",
            "actor_id",
            "details__id",
            "details__name",
        )
        expected = [
            (
                "recrutement",
                recrutement.pk,
                "EtapeSupprimee",
                test_user.username,
                str(etape.id),
                etape.nom,
            )
            for etape in (reception, entretien, refus)
        ]
        expected += [
            (
                "recrutement",
                recrutement.pk,
                "EtapeAjoutee",
                test_user.username,
                e["uuid"],
                e["nom"],
            )
            for e in response.json()
        ]
        expected.append(
            (
                "recrutement",
                recrutement.pk,
                "RecrutementEtapesReinitialisees",
                test_user.username,
                None,
                None,
            )
        )
        assert sorted(entries, key=str) == sorted(expected, key=str)

    def test_forbidden_post_logs_nothing(self, authenticated_client, test_user):
        _, organisme = create_organisme_with_agent(
            role=AgentOrganismeRole.AGENT, utilisateur=test_user
        )
        recrutement, *_ = _recrutement_with_etapes(organisme)

        response = authenticated_client.post(_init_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert not AuditLogModel.objects.exists()

    def test_bad_request_post_logs_nothing(self, authenticated_client, test_user):
        organisme, recrutement, reception, *_ = _superviseur_recrutement(test_user)
        CandidatureDjangoFactory(etape=reception)

        response = authenticated_client.post(_init_url(organisme.id, recrutement.pk))

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert not AuditLogModel.objects.exists()


def _item(etape, **surcharges):
    categories = {"entree": "ENTREE", "en_cours": "EN_COURS", "refus": "REFUS"}
    return {
        "uuid": str(etape.id),
        "nom": etape.nom,
        "categorie": categories[etape.categorie],
        **surcharges,
    }


def _accepte(nom="Recrutement"):
    return {"nom": nom, "categorie": "ACCEPTE"}


def _payload_neuf():
    return [
        {"nom": "Réception", "categorie": "ENTREE"},
        {"nom": "Entretien", "categorie": "EN_COURS"},
        {"nom": "Refus", "categorie": "REFUS"},
        _accepte(),
    ]


def _avec_second_entretien(recrutement, reception, entretien, refus, **kwargs):
    second = EtapeDjangoFactory(
        recrutement=recrutement, nom="Second", categorie="en_cours", **kwargs
    )
    recrutement.ordre_etapes = [
        str(e.id) for e in (reception, entretien, second, refus)
    ]
    recrutement.save(update_fields=["ordre_etapes"])
    return second


class TestUpdateRecrutementEtapesView:
    @pytest.mark.parametrize(
        "arrange",
        [
            pytest.param(_superviseur, id="superviseur"),
            pytest.param(_agent_responsable, id="agent_responsable"),
            pytest.param(_staff_without_liaison, id="staff_without_liaison"),
        ],
    )
    def test_adds_an_etape_and_keeps_the_existing_ones(
        self, authenticated_client, test_user, arrange
    ):
        organisme, recrutement, (reception, entretien, refus) = arrange(test_user)
        payload = [_item(reception), _item(entretien), _item(refus), _accepte()]

        response = authenticated_client.patch(
            _etapes_url(organisme.id, recrutement.pk), data=payload, format="json"
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()[:3] == [
            {
                "uuid": str(e.id),
                "nom": e.nom,
                "categorie": c,
                "motif_refus_required": c == "REFUS",
                "etape_actions": a,
            }
            for e, c, a in (
                (reception, "ENTREE", ["rename_etape", "insert_etape_after"]),
                (
                    entretien,
                    "EN_COURS",
                    [
                        "rename_etape",
                        "move_etape",
                        "insert_etape_before",
                        "insert_etape_after",
                    ],
                ),
                (refus, "REFUS", ["rename_etape", "insert_etape_before"]),
            )
        ]
        nouvelle = response.json()[3]
        assert nouvelle["nom"] == "Recrutement"
        assert nouvelle["categorie"] == "ACCEPTE"
        assert nouvelle["etape_actions"] == ["rename_etape"]
        recrutement.refresh_from_db()
        assert recrutement.ordre_etapes == [e["uuid"] for e in response.json()]
        assert EtapeModel.objects.get(id=nouvelle["uuid"]).categorie == "accepte"

    def test_renames_and_reorders_etapes_and_logs_them(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        second = _avec_second_entretien(recrutement, reception, entretien, refus)
        payload = [
            _item(reception),
            _item(second),
            _item(entretien, nom="Entretien RH"),
            _item(refus),
            _accepte(),
        ]

        response = authenticated_client.patch(
            _etapes_url(organisme.id, recrutement.pk), data=payload, format="json"
        )

        assert response.status_code == status.HTTP_200_OK
        recrutement.refresh_from_db()
        assert recrutement.ordre_etapes[:4] == [
            str(e.id) for e in (reception, second, entretien, refus)
        ]
        assert EtapeModel.objects.get(id=entretien.id).nom == "Entretien RH"
        nouvelle_id = UUID(response.json()[-1]["uuid"])
        entries = AuditLogModel.objects.values_list(
            "object_type",
            "object_id",
            "action",
            "actor_id",
            "details__id",
            "details__name",
            "details__old_name",
        )
        expected = [
            (
                "recrutement",
                recrutement.pk,
                action,
                test_user.username,
                str(etape_id),
                nom,
                old_name,
            )
            for etape_id, action, nom, old_name in [
                (second.id, "EtapeReordonnee", "Second", None),
                (entretien.id, "EtapeReordonnee", "Entretien RH", None),
                (entretien.id, "EtapeRenommee", "Entretien RH", "Entretien"),
                (nouvelle_id, "EtapeAjoutee", response.json()[-1]["nom"], None),
            ]
        ]
        expected.append(
            (
                "recrutement",
                recrutement.pk,
                "RecrutementEtapesMisesAJour",
                test_user.username,
                None,
                None,
                None,
            )
        )
        assert sorted(entries, key=str) == sorted(expected, key=str)

    def test_patched_etapes_carry_their_actions(self, authenticated_client, test_user):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        second = _avec_second_entretien(recrutement, reception, entretien, refus)
        CandidatureDjangoFactory(etape=second)
        payload = [
            _item(reception),
            _item(entretien),
            _item(second),
            _item(refus),
            _accepte(),
        ]

        response = authenticated_client.patch(
            _etapes_url(organisme.id, recrutement.pk), data=payload, format="json"
        )

        assert response.status_code == status.HTTP_200_OK
        actions = {e["nom"]: e["etape_actions"] for e in response.json()}
        assert actions["Entretien"] == EN_COURS_ACTIONS
        assert "delete_etape" not in actions["Second"]
        assert "move_etape" in actions["Second"]

    def test_deletes_an_etape_without_candidatures(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        second = _avec_second_entretien(recrutement, reception, entretien, refus)
        payload = [_item(reception), _item(entretien), _item(refus), _accepte()]

        response = authenticated_client.patch(
            _etapes_url(organisme.id, recrutement.pk), data=payload, format="json"
        )

        assert response.status_code == status.HTTP_200_OK
        assert not EtapeModel.objects.filter(id=second.id).exists()
        assert AuditLogModel.objects.filter(
            object_id=recrutement.pk,
            action=AuditAction.ETAPE_DELETED,
            details__id=str(second.id),
        ).exists()

    def test_etape_with_candidatures_cannot_be_deleted(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        second = _avec_second_entretien(recrutement, reception, entretien, refus)
        CandidatureDjangoFactory(etape=second)
        ordre_avant = recrutement.ordre_etapes
        payload = [_item(reception), _item(entretien), _item(refus), _accepte()]

        response = authenticated_client.patch(
            _etapes_url(organisme.id, recrutement.pk), data=payload, format="json"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json() == {
            "error": SupressionEtapeImpossible(second.id, 1).message
        }
        recrutement.refresh_from_db()
        assert recrutement.ordre_etapes == ordre_avant
        assert EtapeModel.objects.filter(id=second.id).exists()
        assert not EtapeModel.objects.filter(nom="Recrutement").exists()
        assert not AuditLogModel.objects.exists()

    def test_unknown_etape_is_a_bad_request(self, authenticated_client, test_user):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        inconnue = uuid4()
        payload = [
            _item(reception),
            {"uuid": str(inconnue), "nom": "Fantôme", "categorie": "EN_COURS"},
            _item(refus),
            _accepte(),
        ]

        response = authenticated_client.patch(
            _etapes_url(organisme.id, recrutement.pk), data=payload, format="json"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json() == {
            "error": RecrutementEtapeIncoherents(
                recrutement_id=recrutement.pk, etape_id=inconnue
            ).message
        }
        assert not AuditLogModel.objects.exists()

    def test_changing_the_categorie_of_an_existing_etape_is_a_bad_request(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        ordre_avant = recrutement.ordre_etapes
        payload = [
            _item(reception),
            _item(entretien),
            {"nom": "Nouveau refus", "categorie": "REFUS"},
            _item(refus, categorie="ACCEPTE"),
        ]

        response = authenticated_client.patch(
            _etapes_url(organisme.id, recrutement.pk), data=payload, format="json"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json() == {
            "error": ConfigurationEtapesInvalide(
                "La catégorie d'une étape existante ne peut pas changer"
            ).message
        }
        recrutement.refresh_from_db()
        assert recrutement.ordre_etapes == ordre_avant
        assert EtapeModel.objects.get(id=refus.id).categorie == "refus"
        assert not AuditLogModel.objects.exists()

    def test_the_same_etape_twice_is_a_bad_request(
        self, authenticated_client, test_user
    ):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        payload = [
            _item(reception),
            _item(entretien),
            _item(entretien, nom="Autre entretien"),
            _item(refus),
            _accepte(),
        ]

        response = authenticated_client.patch(
            _etapes_url(organisme.id, recrutement.pk), data=payload, format="json"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json() == {
            "error": ConfigurationEtapesInvalide(
                "Chaque étape existante ne peut figurer qu'une fois"
            ).message
        }
        assert not AuditLogModel.objects.exists()

    def test_invalid_sequence_is_a_bad_request(self, authenticated_client, test_user):
        organisme, recrutement, reception, entretien, refus = _superviseur_recrutement(
            test_user
        )
        payload = [_item(reception), _item(entretien), _item(refus)]

        response = authenticated_client.patch(
            _etapes_url(organisme.id, recrutement.pk), data=payload, format="json"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json() == {
            "error": ConfigurationEtapesInvalide(
                "La dernière étape doit être de catégorie ACCEPTE"
            ).message
        }

    @pytest.mark.parametrize("arrange", FORBIDDEN_ARRANGES)
    def test_is_forbidden(self, authenticated_client, test_user, arrange):
        organisme_id, recrutement_id, erreur = arrange(test_user)

        response = authenticated_client.patch(
            _etapes_url(organisme_id, recrutement_id),
            data=_payload_neuf(),
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json() == {"error": erreur.message}
        assert not AuditLogModel.objects.exists()

    @pytest.mark.parametrize("arrange", NOT_FOUND_ARRANGES)
    def test_returns_404(self, authenticated_client, test_user, arrange):
        organisme_id, recrutement_id, erreur = arrange(test_user)

        response = authenticated_client.patch(
            _etapes_url(organisme_id, recrutement_id),
            data=_payload_neuf(),
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {"error": erreur.message}
