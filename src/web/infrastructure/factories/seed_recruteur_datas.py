import os
import secrets
from datetime import UTC, datetime
from pathlib import Path
from typing import TypedDict
from uuid import UUID

from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from referentiel.value_objects.category import Category
from referentiel.value_objects.verse import Verse

from domain.candidate.value_objects.statut_candidature import StatutCandidature
from domain.recruteur.value_objects.categorie_etapes_recrutement import (
    CategorieEtapeRecrutement,
)
from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.candidate.enums.type_document import TypeDocument
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.candidate.models.document import DocumentModel
from infrastructure.django_apps.ingestion.models.source import SourceModel
from infrastructure.django_apps.messagerie.models import (
    ConversationModel,
    MessageDocumentModel,
    MessageModel,
)
from infrastructure.django_apps.recruteur.models.note import NoteModel
from infrastructure.django_apps.recruteur.models.organisme import (
    OrganismeAgentModel,
    OrganismeModel,
    OrganismeQuerySet,
)
from infrastructure.django_apps.recruteur.models.recrutement import (
    RecrutementModel,
)
from infrastructure.django_apps.referentiel.models.metier import MetierModel
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferQuerySet,
)
from infrastructure.django_apps.users.models import (
    ProfilAgentModel,
    ProfilCandidatModel,
    UserModel,
)
from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
)
from infrastructure.factories.candidate.document_django_factory import (
    DocumentDjangoFactory,
)
from infrastructure.factories.identite.agent_django_factory import AgentDjangoFactory
from infrastructure.factories.identite.candidat_django_factory import (
    CandidatDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeAgentDjangoFactory,
    OrganismeDjangoFactory,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.ingestion.source_django_factory import (
    SourceDjangoFactory,
)
from infrastructure.factories.messagerie.conversation_django_factory import (
    ConversationDjangoFactory,
    ConversationLectureDjangoFactory,
    MessageDjangoFactory,
    MessageDocumentDjangoFactory,
)
from infrastructure.factories.recruteur.etapes_recrutement_factory import (
    EtapeRecrutementFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
    RecrutementDjangoFactory,
)
from infrastructure.factories.referentiel.metier_django_factory import (
    MetierDjangoFactory,
)
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)

# Sentinelle pour l'idempotence : si cet email existe, le seed a déjà tourné.
_SEED_SENTINEL_EMAIL = "marie.dupont.gouv.fr@yopmail.com"

_ORGANISME_SIRET = "21050023700354"
_ORGANISME_UUID = UUID("00000000-0000-0000-0000-000000000000")

_BRIANCON_UUID = UUID("00000000-0000-0000-0000-000000000001")
_CHU_UUID = UUID("00000000-0000-0000-0000-000000000002")

# The ATS accessibility and end-to-end tests rely on the agents, roles, offers
# and candidats of this seed, named in tests/presentation/ats/seed.py.

# Organismes du seed : le second sert à éprouver la bascule d'organisme,
# le troisième reste sans recrutement pour éprouver l'état vide.
_ORGANISMES_SPECS = [
    {
        "entity_id": _ORGANISME_UUID,
        "nom": "Ministère de la Transition Écologique",
        "versant": Verse.FPE,
        "siret": _ORGANISME_SIRET,
    },
    {
        "entity_id": _BRIANCON_UUID,
        "nom": "Commune de Briançon",
        "versant": Verse.FPT,
        "siret": "21050056100019",
    },
    {
        "entity_id": _CHU_UUID,
        "nom": "CHU de Bordeaux",
        "versant": Verse.FPH,
        "siret": "26330001500017",
    },
]

# Sources des offres du seed (toutes visibles dans /fret/, sans authentification) :
# Marie est rattachée à la première, Marc aux deux, les autres agents à aucune.
_SOURCE_MTE_UUID = UUID("00000000-0000-0000-0000-0000000000a1")
_SOURCE_BRIANCON_UUID = UUID("00000000-0000-0000-0000-0000000000a2")
_SOURCES_SPECS = {
    _SOURCE_MTE_UUID: "seed-ministere-transition-ecologique",
    _SOURCE_BRIANCON_UUID: "seed-commune-briancon",
}

_ALL_SEED_ORGANISME_SIRETS = [spec["siret"] for spec in _ORGANISMES_SPECS]

_AGENTS_SPECS = [
    {"prenom": "Marie", "nom": "Dupont", "email": _SEED_SENTINEL_EMAIL},
    {
        "prenom": "Paul",
        "nom": "Bernard",
        "email": "paul.bernard.gouv.fr@yopmail.com",
    },
    {
        "prenom": "Claire",
        "nom": "Moreau",
        "email": "claire.moreau.gouv.fr@yopmail.com",
    },
    {
        "prenom": "David",
        "nom": "Roux",
        "email": "david.roux.gouv.fr@yopmail.com",
    },
    {
        "prenom": "Marc",
        "nom": "Pelletier",
        "email": "marc.pelletier.gouv.fr@yopmail.com",
    },
]

_ADMIN_SPEC = {
    "prenom": "Isabelle",
    "nom": "Girard",
    "email": "isabelle.girard.gouv.fr@yopmail.com",
}

_CANDIDATS_SPECS = [
    {"prenom": "Alice", "nom": "Martin", "email": "alice.martin@example.com"},
    {"prenom": "Thomas", "nom": "Petit", "email": "thomas.petit@example.com"},
    {"prenom": "Sophie", "nom": "Leblanc", "email": "sophie.leblanc@example.com"},
    {"prenom": "Lucas", "nom": "Fontaine", "email": "lucas.fontaine@example.com"},
    {"prenom": "Emma", "nom": "Rousseau", "email": "emma.rousseau@example.com"},
    {"prenom": "Hugo", "nom": "Garnier", "email": "hugo.garnier@example.com"},
    {"prenom": "Léa", "nom": "Chevalier", "email": "lea.chevalier@example.com"},
    {"prenom": "Nathan", "nom": "Morel", "email": "nathan.morel@example.com"},
]

_LEGACY_CANDIDAT_EMAILS = [
    s["email"].replace("@example.com", "@candidat.fr") for s in _CANDIDATS_SPECS
]
_ALL_SEED_EMAILS = [
    s["email"] for s in _AGENTS_SPECS + _CANDIDATS_SPECS + [_ADMIN_SPEC]
] + _LEGACY_CANDIDAT_EMAILS

_METIERS_SPECS = [
    {
        "libelle_long": "Chargé de mission numérique",
        "domaine_fonctionnel_code": "NUM",
        "offer_family_code": "ERNUM001",
    },
    {
        "libelle_long": "Juriste droit public",
        "domaine_fonctionnel_code": "JUR",
        "offer_family_code": "ERJUR001",
    },
]

_OFFRES_ACTIVES_SPECS = [
    {
        "title": "Chargé de mission numérique",
        "reference": "REF-2025-001",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 22, tzinfo=UTC),
    },
    {
        "title": "Responsable RH",
        "reference": "REF-2025-002",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 22, tzinfo=UTC),
    },
    {
        "title": "Ingénieur infrastructure cloud",
        "reference": "REF-2025-003",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 21, tzinfo=UTC),
    },
    {
        "title": "Juriste droit public",
        "reference": "REF-2025-004",
        "verse": Verse.FPT.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 21, tzinfo=UTC),
    },
    {
        "title": "Chargé de communication",
        "reference": "REF-2025-005",
        "verse": Verse.FPE.value,
        "categories": [Category.B.value],
        "publication_date": datetime(2025, 6, 2, tzinfo=UTC),
    },
    {
        "title": "Analyste budgétaire",
        "reference": "REF-2025-006",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 1, tzinfo=UTC),
    },
    {
        "title": "Chargé de mission",
        "reference": "REF-2025-007",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 1, tzinfo=UTC),
    },
]

_OFFRES_ARCHIVEES_SPECS = [
    {
        "title": "Directeur des systèmes d'information",
        "reference": "REF-2024-A01",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2024, 12, 1, tzinfo=UTC),
        "archived_at": timezone.make_aware(datetime(2025, 3, 1)),
    },
    {
        "title": "Chef de projet transformation numérique",
        "reference": "REF-2024-A02",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2024, 11, 15, tzinfo=UTC),
        "archived_at": timezone.make_aware(datetime(2025, 2, 15)),
    },
    {
        "title": "Conseiller en mobilité professionnelle",
        "reference": "REF-2024-A03",
        "verse": Verse.FPT.value,
        "categories": [Category.B.value],
        "publication_date": datetime(2024, 10, 1, tzinfo=UTC),
        "archived_at": timezone.make_aware(datetime(2025, 1, 15)),
    },
]

_OFFRES_BRIANCON_SPECS = [
    {
        "title": "Agent technique polyvalent",
        "reference": "REF-2025-B01",
        "verse": Verse.FPT.value,
        "categories": [Category.C.value],
        "publication_date": datetime(2025, 5, 12, tzinfo=UTC),
    },
    {
        "title": "Responsable des services techniques",
        "reference": "REF-2025-B02",
        "verse": Verse.FPT.value,
        "categories": [Category.B.value],
        "publication_date": datetime(2025, 5, 20, tzinfo=UTC),
    },
]


# Auteur ou lecteur désignant le candidat de la candidature ; sinon prénom d'agent.
_CANDIDAT = "candidat"


class _ConversationSpec(TypedDict):
    candidature: tuple[int, int]
    objet: str
    messages: list[tuple[str, str, bool]]
    lectures: dict[str, int]


# Conversations sur le recrutement de offres_actives[0] (Marie responsable, Paul
# recruteur). "candidature" : (index dans candidats, index dans offres_actives).
# "lectures" : index du dernier message lu par chaque lecteur ; un lecteur absent
# n'a jamais ouvert la conversation. Thomas (candidats[1]) reste sans conversation.
_CONVERSATIONS_SPECS: list[_ConversationSpec] = [
    {
        "candidature": (0, 0),
        "objet": "Pièces justificatives",
        "messages": [
            (
                "Marie",
                (
                    "Bonjour, pouvez-vous nous transmettre vos justificatifs de "
                    "diplômes et d'expérience ?"
                ),
                False,
            ),
            (
                _CANDIDAT,
                "Bonjour, vous trouverez ci-joint l'ensemble des justificatifs.",
                True,
            ),
            ("Paul", "Merci, votre dossier est complet.", False),
        ],
        "lectures": {"Marie": 1, "Paul": 2, _CANDIDAT: 2},
    },
    {
        "candidature": (0, 0),
        "objet": "Convocation à l'entretien",
        "messages": [
            (
                "Paul",
                (
                    "Vous êtes convoqué(e) à un entretien le 3 octobre à 10h. "
                    "Pouvez-vous confirmer votre présence ?"
                ),
                False,
            ),
        ],
        "lectures": {"Paul": 0},
    },
    {
        "candidature": (2, 0),
        "objet": "Question sur le poste",
        "messages": [
            ("Marie", "Bonjour, avez-vous des questions sur le poste ?", False),
            (_CANDIDAT, "Oui : le poste est-il ouvert au télétravail ?", False),
            ("Marie", "Oui, jusqu'à deux jours par semaine.", False),
        ],
        "lectures": {"Marie": 2, _CANDIDAT: 2},
    },
]


_SEED_CV = Path(__file__).parent / "seed_documents" / "cv.pdf"


def _seed_cv(candidature: CandidatureModel, utilisateur: UserModel) -> None:
    contenu = _SEED_CV.read_bytes()
    nom_original = f"CV {utilisateur.get_full_name()}.pdf"
    DocumentDjangoFactory(
        candidature=candidature,
        type_document=TypeDocument.CV.value,
        fichier=ContentFile(contenu, name=nom_original),
        nom_original=nom_original,
        content_type="application/pdf",
        taille=len(contenu),
        depose_par=utilisateur,
    )


def _seed_piece_jointe(message: MessageModel, utilisateur: UserModel) -> None:
    contenu = _SEED_CV.read_bytes()
    nom_original = f"Justificatifs {utilisateur.get_full_name()}.pdf"
    document = DocumentDjangoFactory(
        candidature=message.conversation.candidature,
        type_document=TypeDocument.PIECE_JUSTIFICATIVE.value,
        fichier=ContentFile(contenu, name=nom_original),
        nom_original=nom_original,
        content_type="application/pdf",
        taille=len(contenu),
        depose_par=utilisateur,
    )
    MessageDocumentDjangoFactory(message=message, document=document)


def _seed_conversation(
    candidature: CandidatureModel,
    agents: dict[str, ProfilAgentModel],
    spec: _ConversationSpec,
) -> None:
    def utilisateur(nom: str) -> UserModel:
        if nom == _CANDIDAT:
            return candidature.candidat.utilisateur
        return agents[nom].utilisateur

    conversation = ConversationDjangoFactory.create(
        candidature=candidature,
        objet=spec["objet"],
    )
    messages = []
    for auteur, contenu, avec_piece_jointe in spec["messages"]:
        message = MessageDjangoFactory.create(
            conversation=conversation,
            auteur=utilisateur(auteur),
            contenu=contenu,
        )
        if avec_piece_jointe:
            _seed_piece_jointe(message, utilisateur(auteur))
        messages.append(message)
    for lecteur, dernier_lu in spec["lectures"].items():
        ConversationLectureDjangoFactory.create(
            conversation=conversation,
            utilisateur=utilisateur(lecteur),
            read_at=messages[dernier_lu].created_at,
        )


def delete_candidatures(candidature_ids: list[UUID]) -> None:
    MessageDocumentModel.objects.filter(
        message__conversation__candidature_id__in=candidature_ids
    ).delete()
    DocumentModel.objects.filter(candidature_id__in=candidature_ids).delete()
    MessageModel.objects.filter(
        conversation__candidature_id__in=candidature_ids
    ).delete()
    ConversationModel.objects.filter(candidature_id__in=candidature_ids).delete()
    NoteModel.objects.filter(candidature_id__in=candidature_ids).delete()
    CandidatureModel.objects.filter(id__in=candidature_ids).delete()


def _seed_offres() -> OfferQuerySet:
    specs = _OFFRES_ACTIVES_SPECS + _OFFRES_ARCHIVEES_SPECS + _OFFRES_BRIANCON_SPECS
    # Not by source: former seeds gave each offer its own random source.
    return OfferModel.objects.filter(
        reference__in=[spec["reference"] for spec in specs],
        title__in=[spec["title"] for spec in specs],
    )


def _seed_organismes() -> OrganismeQuerySet:
    return OrganismeModel.objects.filter(siret__in=_ALL_SEED_ORGANISME_SIRETS)


def _count_foreign_data() -> tuple[int, int]:
    recrutements = RecrutementModel.objects.filter(
        organisme__in=_seed_organismes()
    ).exclude(offre__in=_seed_offres())
    agents = (
        OrganismeAgentModel.objects.active()
        .filter(organisme__in=_seed_organismes())
        .exclude(agent__utilisateur__email__in=_ALL_SEED_EMAILS)
    )
    return recrutements.count(), agents.values("agent_id").distinct().count()


def _delete_seed_data() -> None:
    seed_usernames = list(
        UserModel.objects.filter(email__in=_ALL_SEED_EMAILS).values_list(
            "username", flat=True
        )
    )

    seed_candidature_ids = list(
        CandidatureModel.objects.filter(
            Q(candidat_id__in=seed_usernames)
            | Q(etape__recrutement__offre__in=_seed_offres())
        ).values_list("id", flat=True)
    )
    delete_candidatures(seed_candidature_ids)

    RecrutementModel.objects.filter(offre__in=_seed_offres()).delete()

    OrganismeAgentModel.objects.filter(organisme__in=_seed_organismes()).delete()
    ProfilAgentModel.objects.filter(utilisateur_id__in=seed_usernames).delete()
    ProfilCandidatModel.objects.filter(utilisateur_id__in=seed_usernames).delete()
    UserModel.objects.filter(email__in=_ALL_SEED_EMAILS).delete()

    _seed_offres().delete()
    SourceModel.objects.filter(source_id__in=_SOURCES_SPECS).delete()
    MetierModel.objects.filter(
        offer_family_code__in=[spec["offer_family_code"] for spec in _METIERS_SPECS],
        libelle_long__in=[spec["libelle_long"] for spec in _METIERS_SPECS],
    ).delete()
    _seed_organismes().delete()


def seed_recruteur_datas(force: bool = False) -> dict:
    if os.environ.get("SCALEWAY_ENV") == "prod":
        return {"status": "production"}
    already_seeded = UserModel.objects.filter(email=_SEED_SENTINEL_EMAIL).exists()
    if already_seeded:
        if not force:
            return {"status": "already_seeded"}
        nb_recrutements, nb_agents = _count_foreign_data()
        if nb_recrutements or nb_agents:
            return {
                "status": "foreign_data",
                "nb_recrutements": nb_recrutements,
                "nb_agents": nb_agents,
            }

    with transaction.atomic():
        if already_seeded:
            _delete_seed_data()

        # -------------------------------------------------------------- #
        # Organisme recruteur                                            #
        # -------------------------------------------------------------- #
        organismes = {
            spec["entity_id"]: OrganismeDjangoFactory(
                id=spec["entity_id"],
                nom=spec["nom"],
                versant=spec["versant"].value,
                siret=spec["siret"],
                gestion_ats=False,
                etapes=EtapeRecrutementFactory.create_entity_batch(),
            )
            for spec in _ORGANISMES_SPECS
        }
        organisme = organismes[_ORGANISME_UUID]

        # -------------------------------------------------------------- #
        # Métiers                                                        #
        # -------------------------------------------------------------- #
        for metier_spec in _METIERS_SPECS:
            MetierDjangoFactory(**metier_spec)

        # -------------------------------------------------------------- #
        # Agents / recruteurs                                            #
        # -------------------------------------------------------------- #
        # Mot de passe généré à chaque seed (visible dans les logs de déploiement)
        seed_password = os.environ.get("SEED_USER_PASSWORD") or secrets.token_urlsafe(
            16
        )
        agents = {
            spec["prenom"]: AgentDjangoFactory(
                utilisateur__first_name=spec["prenom"],
                utilisateur__last_name=spec["nom"],
                utilisateur__email=spec["email"],
                utilisateur__password=seed_password,
            )
            for spec in _AGENTS_SPECS
        }

        # Marie est responsable du premier organisme, Paul et Claire en sont membres.
        # Marc est membre du premier et responsable du second : c'est lui qui permet
        # d'éprouver la bascule d'organisme et l'apparition des pages de paramètres.
        # David ne l'est d'aucun, pour éprouver la navigation vide et le refus d'accès.
        _ATTACHEMENTS = [
            (_ORGANISME_UUID, "Marie", AgentOrganismeRole.SUPERVISEUR),
            (_ORGANISME_UUID, "Paul", AgentOrganismeRole.AGENT),
            (_ORGANISME_UUID, "Claire", AgentOrganismeRole.AGENT),
            (_ORGANISME_UUID, "Marc", AgentOrganismeRole.AGENT),
            (_BRIANCON_UUID, "Marc", AgentOrganismeRole.SUPERVISEUR),
        ]
        for organisme_uuid, agent_prenom, role in _ATTACHEMENTS:
            OrganismeAgentDjangoFactory(
                organisme=organismes[organisme_uuid],
                agent=agents[agent_prenom],
                role=role.value,
            )

        # -------------------------------------------------------------- #
        # Administrateur (staff, hors organisme)                         #
        # -------------------------------------------------------------- #
        admin = UtilisateurDjangoFactory(
            password=seed_password,
            is_staff=True,
            first_name=_ADMIN_SPEC["prenom"],
            last_name=_ADMIN_SPEC["nom"],
            email=_ADMIN_SPEC["email"],
        )

        # -------------------------------------------------------------- #
        # Sources (rattachées aux agents)                                #
        # -------------------------------------------------------------- #
        sources = {
            source_id: SourceDjangoFactory(source_id=source_id, slug=slug)
            for source_id, slug in _SOURCES_SPECS.items()
        }
        source_mte = sources[_SOURCE_MTE_UUID]
        source_briancon = sources[_SOURCE_BRIANCON_UUID]
        agents["Marie"].utilisateur.sources.add(source_mte)  # type: ignore[attr-defined]
        agents["Marc"].utilisateur.sources.add(  # type: ignore[attr-defined]
            source_mte, source_briancon
        )

        # -------------------------------------------------------------- #
        # Offres actives (6)                                             #
        # -------------------------------------------------------------- #
        offres_actives = [
            OfferDjangoFactory(source=source_mte, organisme=organisme, **spec)
            for spec in _OFFRES_ACTIVES_SPECS
        ]

        # -------------------------------------------------------------- #
        # Offres archivées (3)                                           #
        # -------------------------------------------------------------- #
        offres_archivees = [
            OfferDjangoFactory(source=source_mte, organisme=organisme, **spec)
            for spec in _OFFRES_ARCHIVEES_SPECS
        ]

        # -------------------------------------------------------------- #
        # Offres du second organisme                                     #
        # -------------------------------------------------------------- #
        offres_briancon = [
            OfferDjangoFactory(
                source=source_briancon,
                organisme=organismes[_BRIANCON_UUID],
                **spec,
            )
            for spec in _OFFRES_BRIANCON_SPECS
        ]

        # -------------------------------------------------------------- #
        # Candidats (8)                                                  #
        # -------------------------------------------------------------- #
        candidats = [
            CandidatDjangoFactory(
                utilisateur__first_name=spec["prenom"],
                utilisateur__last_name=spec["nom"],
                utilisateur__email=spec["email"],
                utilisateur__password=seed_password,
            )
            for spec in _CANDIDATS_SPECS
        ]

        # -------------------------------------------------------------- #
        # Recrutements (1 / offre active et archivée): étapes + responsables
        # -------------------------------------------------------------- #
        marie = agents["Marie"]
        paul = agents["Paul"]
        claire = agents["Claire"]
        marc = agents["Marc"]

        recrutements_specs = [
            (
                _ORGANISME_UUID,
                offres_actives[0],
                marie,
                (paul, AgentRecrutementRole.RECRUTEUR),
            ),
            (
                _ORGANISME_UUID,
                offres_actives[1],
                marie,
                (paul, AgentRecrutementRole.RECRUTEUR),
            ),
            (
                _ORGANISME_UUID,
                offres_actives[2],
                marie,
                (paul, AgentRecrutementRole.RECRUTEUR),
            ),
            (
                _ORGANISME_UUID,
                offres_actives[3],
                claire,
                (paul, AgentRecrutementRole.CONTRIBUTEUR),
            ),
            (_ORGANISME_UUID, offres_actives[4], claire, None),
            (_ORGANISME_UUID, offres_actives[5], claire, None),
            (
                _ORGANISME_UUID,
                offres_actives[6],
                marie,
                (paul, AgentRecrutementRole.RECRUTEUR),
            ),
            (_ORGANISME_UUID, offres_archivees[0], claire, None),
            (_ORGANISME_UUID, offres_archivees[1], claire, None),
            (_ORGANISME_UUID, offres_archivees[2], claire, None),
            (_BRIANCON_UUID, offres_briancon[0], marc, None),
            (_BRIANCON_UUID, offres_briancon[1], marc, None),
        ]

        recrutements = []
        for organisme_uuid, offre, responsable, extra_agent in recrutements_specs:
            recrutement = RecrutementDjangoFactory(
                offre=offre,
                organisme=organismes[organisme_uuid],
                agent_link__agent=responsable,
                agent_link__role=AgentRecrutementRole.RESPONSABLE.value,
            )
            if extra_agent is not None:
                extra_agent_model, extra_agent_role = extra_agent
                RecrutementAgentDjangoFactory(
                    recrutement=recrutement,
                    agent=extra_agent_model,
                    role=extra_agent_role.value,
                )
            recrutements.append(recrutement)

        # -------------------------------------------------------------- #
        # Candidatures                                                   #
        # -------------------------------------------------------------- #
        candidatures_specs = [
            (candidats[0], offres_actives[0], StatutCandidature.SOUMISE),
            (candidats[1], offres_actives[0], StatutCandidature.INITIAL),
            (candidats[2], offres_actives[0], StatutCandidature.SOUMISE),
            (candidats[0], offres_actives[1], StatutCandidature.SOUMISE),
            (candidats[3], offres_actives[1], StatutCandidature.INITIAL),
            (candidats[4], offres_actives[2], StatutCandidature.SOUMISE),
            (candidats[5], offres_actives[3], StatutCandidature.SOUMISE),
            (candidats[6], offres_actives[3], StatutCandidature.INITIAL),
            (candidats[1], offres_actives[4], StatutCandidature.SOUMISE),
            (candidats[7], offres_actives[5], StatutCandidature.INITIAL),
        ]

        candidatures = {}
        recrutements_by_offre_id = {
            r.pk: r  # type: ignore[attr-defined]
            for r in recrutements
        }
        for candidat_model, offre_model, statut in candidatures_specs:
            recrutement = recrutements_by_offre_id[offre_model.id]
            etape = recrutement.etapes.get(  # type: ignore[attr-defined]
                categorie=CategorieEtapeRecrutement.ENTREE.value
            )
            candidature = CandidatureDjangoFactory(
                candidat=candidat_model,
                etape=etape,
                statut=statut.value,
            )
            candidatures[(candidat_model, offre_model)] = candidature
            if statut == StatutCandidature.SOUMISE:
                _seed_cv(candidature, candidat_model.utilisateur)  # type: ignore[arg-type]

        # -------------------------------------------------------------- #
        # Messagerie                                                     #
        # -------------------------------------------------------------- #
        for spec in _CONVERSATIONS_SPECS:
            candidat_index, offre_index = spec["candidature"]
            candidature = candidatures[
                (candidats[candidat_index], offres_actives[offre_index])
            ]
            _seed_conversation(candidature, agents, spec)  # type: ignore[arg-type]

        return {
            "status": "seeded",
            "organisme_id": str(organisme.id),
            "nb_offres_actives": len(offres_actives),
            "nb_offres_archivees": len(offres_archivees),
            "nb_candidats": len(candidats),
            "nb_agents": len(agents),
            "nb_sources": len(sources),
            "nb_recrutements": len(recrutements),
            "nb_conversations": len(_CONVERSATIONS_SPECS),
            "seed_password": seed_password,
            "admin_email": admin.email,
        }
