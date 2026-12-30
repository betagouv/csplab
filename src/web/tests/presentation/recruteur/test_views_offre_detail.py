from datetime import UTC, datetime
from uuid import uuid4

import pytest
from django.urls import reverse
from referentiel.value_objects.job_family_referential import JobFamilyReferential
from referentiel.value_objects.source_type import SourceType
from rest_framework import status

from domain.recruteur.value_objects.roles import AgentOffreRole, AgentOrganismeRole
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferStatus,
    UnpublicationReason,
)
from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
    create_organisme_with_agent,
)
from infrastructure.factories.ingestion.talentsoft_organisme_django_factory import (
    TalentsoftOrganismeDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementDjangoFactory,
)
from infrastructure.factories.referentiel.emploi_reference_django_factory import (
    EmploiReferenceDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)

CANDIDATURES_COUNT = 2
EXPECTED_QUERY_COUNT = (
    2  # authentification
    + 1  # organisme
    + 1  # agent's role in the organisme
    + 1  # offre
    + 1  # localisations
    + 1  # agent's rights on the offres
    + 1  # organisme's gestion_ats
)


def _url(organisme_uuid, offre_uuid):
    return reverse(
        "recruteur:organisme_offre",
        kwargs={"organisme_uuid": organisme_uuid, "offre_uuid": offre_uuid},
    )


def _organisme_of(test_user, role=AgentOrganismeRole.SUPERVISEUR):
    _, organisme = create_organisme_with_agent(role=role, utilisateur=test_user)
    return organisme


def _superviseur(test_user):
    return _organisme_of(test_user)


def _agent_without_recrutement(test_user):
    return _organisme_of(test_user, role=AgentOrganismeRole.AGENT)


def _staff(test_user):
    test_user.is_staff = True
    test_user.save(update_fields=["is_staff"])
    return OrganismeDjangoFactory()


def _revoked_member(test_user):
    organisme = _organisme_of(test_user)
    organisme.agents_liaisons.update(date_revocation=datetime.now(tz=UTC))
    return organisme.pk, OfferDjangoFactory(organisme=organisme).pk


def _superviseur_of_another_organisme(test_user):
    _organisme_of(test_user)
    organisme = OrganismeDjangoFactory()
    return organisme.pk, OfferDjangoFactory(organisme=organisme).pk


def _offre_of_another_organisme_via_talentsoft(test_user):
    talentsoft_organisme = TalentsoftOrganismeDjangoFactory(
        organisme=OrganismeDjangoFactory()
    )
    offre = OfferDjangoFactory(talentsoft_organisme_entity_code=talentsoft_organisme)
    return _organisme_of(test_user).pk, offre.pk


def _offre_without_organisme(test_user):
    return _organisme_of(test_user).pk, OfferDjangoFactory().pk


def _unknown_offre(test_user):
    return _organisme_of(test_user).pk, uuid4()


def _name(prepare):
    return prepare.__name__.removeprefix("_")


def _offre_with_candidatures(organisme, count=CANDIDATURES_COUNT, **kwargs):
    offre = OfferDjangoFactory(organisme=organisme, **kwargs)
    recrutement = RecrutementDjangoFactory(offre=offre, organisme=organisme)
    for _ in range(count):
        CandidatureDjangoFactory(etape__recrutement=recrutement)
    return offre


class TestOffreDetailView:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(_url(uuid4(), uuid4()))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.parametrize(
        "prepare", [_superviseur, _agent_without_recrutement, _staff], ids=_name
    )
    def test_reads_the_offre(self, authenticated_client, test_user, prepare):
        organisme = prepare(test_user)
        offre = OfferDjangoFactory(organisme=organisme)

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["uuid"] == str(offre.pk)

    @pytest.mark.parametrize(
        ("offre_kwargs", "statut", "motif_depublication"),
        [
            pytest.param({}, "publiee", None, id="published"),
            pytest.param(
                {
                    "status": OfferStatus.UNPUBLISHED,
                    "unpublication_reason": UnpublicationReason.PAUSED,
                },
                "depubliee",
                "pause",
                id="paused",
            ),
            pytest.param(
                {
                    "status": OfferStatus.UNPUBLISHED,
                    "unpublication_reason": UnpublicationReason.ENDED,
                },
                "depubliee",
                "date_fin",
                id="ended",
            ),
            pytest.param({"status": OfferStatus.DRAFT}, "brouillon", None, id="draft"),
            pytest.param(
                {"archived_at": datetime(2024, 3, 1, tzinfo=UTC)},
                "archivee",
                None,
                id="archived",
            ),
        ],
    )
    def test_exposes_the_statut(
        self, authenticated_client, test_user, offre_kwargs, statut, motif_depublication
    ):
        organisme = _superviseur(test_user)
        offre = OfferDjangoFactory(organisme=organisme, **offre_kwargs)

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["statut"] == statut
        assert body["motif_depublication"] == motif_depublication

    @pytest.mark.parametrize(
        "prepare",
        [
            _revoked_member,
            _superviseur_of_another_organisme,
            _offre_of_another_organisme_via_talentsoft,
            _offre_without_organisme,
            _unknown_offre,
        ],
        ids=_name,
    )
    def test_is_not_found(self, authenticated_client, test_user, prepare):
        organisme_uuid, offre_uuid = prepare(test_user)

        response = authenticated_client.get(_url(organisme_uuid, offre_uuid))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == {
            "code": "not_found",
            "message": "Ressource introuvable.",
        }

    def test_exposes_a_complete_offre(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        EmploiReferenceDjangoFactory(code="ERNUM001", label="Développeur")
        offre = OfferDjangoFactory(
            organisme=organisme,
            reference="REF-1",
            title="Développeuse",
            code_emploi_csp="ERNUM001",
            job_family_referential=JobFamilyReferential.RMFPV2,
            categories=["A", "B"],
            offer_nature="TITULAIRE_CONTRACTUEL",
            contract_kind="CDD_CDI",
            job_vacancy="SUSCEPTIBLE_VACANT",
            job_vacancy_date=datetime(2024, 3, 1, tzinfo=UTC),
            position_count=3,
            mission="Développer",
            profile="Curieuse",
            employer="Une administration",
            exercise_conditions="Astreintes",
            complements="Restaurant collectif",
            publication_date=datetime(2024, 1, 15, tzinfo=UTC),
            end_publication_date=datetime(2024, 2, 15, tzinfo=UTC),
            location_label="Paris",
            latitude=48.85,
            longitude=2.35,
            contacts=[{"role": "principal", "texte": "Une personne", "emails": []}],
            application_email="candidature@example.com",
            criteria={
                "diplome_niveau": 7,
                "diplome": "Diplôme d'ingénieur",
                "experience": "CONFIRME",
                "specialisations": ["Informatique"],
                "documents_requis": ["CV"],
                "documents_optionnels": [],
                "competences_requises": "Python",
                "langues": [{"iso_code": "EN", "niveau": "B2"}],
            },
            conditions={
                "salaire_titulaire": "Selon grille",
                "salaire_contractuel": "3 000 €",
                "duree_contrat": "3 ans",
                "temps_travail": "TEMPS_PLEIN",
                "ouvert_aux_militaires": "OUI",
                "lieu_de_travail": "TELETRAVAIL",
                "management": "SANS",
                "bases_legales": "Article L332-2",
                "note_ouverture_poste_url": "https://www.legifrance.gouv.fr/jorf/id/1",
            },
        )
        OfferModel.objects.filter(pk=offre.pk).update(
            created_at=datetime(2024, 1, 10, tzinfo=UTC)
        )

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {
            "uuid": str(offre.pk),
            "reference": "REF-1",
            "intitule": "Développeuse",
            "statut": "publiee",
            "motif_depublication": None,
            "nombre_postes": 3,
            "nature_offre": "TITULAIRE_CONTRACTUEL",
            "categorie_offre": "A",
            "localisations": [
                {
                    "zone_geographique": "EU",
                    "pays": "FRA",
                    "region": "11",
                    "departement": "75",
                    "localisation_label": "Paris",
                    "latitude": 48.85,
                    "longitude": 2.35,
                }
            ],
            "date_creation": "2024-01-10T00:00:00Z",
            "date_publication": "2024-01-15T00:00:00Z",
            "date_fin_publication": "2024-02-15T00:00:00Z",
            "nombre_candidatures": None,
            "metier": {"code": "ERNUM001", "libelle": "Développeur"},
            "mission": "Développer",
            "profil": "Curieuse",
            "employeur": "Une administration",
            "conditions_exercice": "Astreintes",
            "complements": "Restaurant collectif",
            "vacance_poste": "SUSCEPTIBLE_VACANT",
            "date_vacance_poste": "2024-03-01T00:00:00Z",
            "type_contrat": "CDD_CDI",
            "criteres": {
                "competences_requises": "Python",
                "experience": "CONFIRME",
                "diplome_niveau": 7,
                "diplome": "Diplôme d'ingénieur",
                "specialisations": ["Informatique"],
                "langues": [{"iso_code": "EN", "niveau": "B2"}],
            },
            "conditions": {
                "temps_travail": "TEMPS_PLEIN",
                "lieu_de_travail": "TELETRAVAIL",
                "management": "SANS",
                "bases_legales": "Article L332-2",
                "note_ouverture_poste_url": "https://www.legifrance.gouv.fr/jorf/id/1",
                "salaire_titulaire": "Selon grille",
                "salaire_contractuel": "3 000 €",
            },
            "offre_actions": ["consulter"],
        }

    def test_exposes_the_actions_of_the_user_on_an_ats_offre(
        self, authenticated_client, test_user
    ):
        organisme = _organisme_of(test_user, role=AgentOrganismeRole.AGENT)
        organisme.agents_liaisons.update(offre_role=AgentOffreRole.PUBLICATEUR.value)
        offre = OfferDjangoFactory(organisme=organisme, source__type=SourceType.ATS)

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["offre_actions"] == [
            "consulter",
            "dupliquer",
            "modifier",
            "mettre_en_pause",
            "prolonger",
        ]

    @pytest.mark.parametrize(
        "gestion_ats,expected",
        [
            (True, "consulter modifier mettre_en_pause prolonger"),
            (False, "consulter"),
        ],
        ids=["gestion_ats", "sans_gestion_ats"],
    )
    def test_exposes_the_actions_of_the_user_on_an_uploaded_offre(
        self, authenticated_client, test_user, gestion_ats, expected
    ):
        organisme = _organisme_of(test_user)
        organisme.gestion_ats = gestion_ats
        organisme.save(update_fields=["gestion_ats"])
        offre = OfferDjangoFactory(organisme=organisme, source__type=SourceType.API)

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["offre_actions"] == expected.split()

    def test_exposes_missing_values_as_null(self, authenticated_client, test_user):
        organisme = _superviseur(test_user)
        offre = OfferDjangoFactory(
            organisme=organisme,
            end_publication_date=None,
            criteria=None,
            conditions={"temps_travail": "TEMPS_PLEIN", "lieu_de_travail": "SUR_SITE"},
        )

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert {name for name, value in body.items() if value is None} == {
            "motif_depublication",
            "nature_offre",
            "date_fin_publication",
            "nombre_candidatures",
            "employeur",
            "conditions_exercice",
            "complements",
            "vacance_poste",
            "date_vacance_poste",
            "type_contrat",
            "criteres",
        }
        assert body["metier"] == {"code": None, "libelle": None}
        assert body["conditions"] == {
            "temps_travail": "TEMPS_PLEIN",
            "lieu_de_travail": "SUR_SITE",
            "management": None,
            "bases_legales": None,
            "note_ouverture_poste_url": None,
            "salaire_titulaire": None,
            "salaire_contractuel": None,
        }

    @pytest.mark.parametrize("count", [0, 2])
    def test_counts_the_candidatures(self, authenticated_client, test_user, count):
        organisme = _superviseur(test_user)
        offre = _offre_with_candidatures(organisme, count=count)
        _offre_with_candidatures(organisme, count=1)

        response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["nombre_candidatures"] == count

    def test_does_not_trigger_n_plus_one_queries(
        self, authenticated_client, test_user, django_assert_num_queries
    ):
        organisme = _superviseur(test_user)
        offre = _offre_with_candidatures(
            organisme,
            localisations=[
                {
                    "area": "EU",
                    "country": "FRA",
                    "region": "11",
                    "department": department,
                }
                for department in ("75", "92")
            ],
        )

        with django_assert_num_queries(EXPECTED_QUERY_COUNT):
            response = authenticated_client.get(_url(organisme.pk, offre.pk))

        assert response.status_code == status.HTTP_200_OK
