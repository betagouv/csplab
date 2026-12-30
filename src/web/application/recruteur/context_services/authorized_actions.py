from collections.abc import Collection, Sequence
from uuid import UUID

from referentiel.value_objects.source_type import SourceType

from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.errors.organisme_permission_errors import (
    OperationOrganismeRefusee,
    OrganismePermissionError,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.value_objects.categorie_etapes_recrutement import (
    CategorieEtapeRecrutement,
)
from domain.recruteur.value_objects.etape_action import EtapeAction
from domain.recruteur.value_objects.offre_action import OffreAction
from domain.recruteur.value_objects.roles import (
    AgentOffreRole,
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.recruteur.models.etape import EtapeModel
from infrastructure.django_apps.recruteur.models.organisme import (
    OrganismeAgentModel,
    OrganismeModel,
)
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferStatus,
)
from infrastructure.django_apps.users.models import UserModel

permissions = PermissionService()

_ACTIONS_ADDED_BY_REDACTEUR = {
    OfferStatus.DRAFT: (OffreAction.MODIFIER, OffreAction.DUPLIQUER),
    OfferStatus.PUBLISHED: (OffreAction.DUPLIQUER,),
    OfferStatus.UNPUBLISHED: (OffreAction.DUPLIQUER,),
    OfferStatus.ARCHIVED: (OffreAction.DUPLIQUER,),
}
_ACTIONS_ADDED_BY_PUBLICATEUR = {
    OfferStatus.DRAFT: (OffreAction.PUBLIER,),
    OfferStatus.PUBLISHED: (
        OffreAction.MODIFIER,
        OffreAction.METTRE_EN_PAUSE,
        OffreAction.PROLONGER,
    ),
    OfferStatus.UNPUBLISHED: (OffreAction.MODIFIER, OffreAction.REMETTRE_EN_LIGNE),
    OfferStatus.ARCHIVED: (),
}


def authorized_actions_of_organisme(
    role: AgentOrganismeRole,
    organisme_id: UUID,
    *,
    utilisateur: UserModel,
    organisme_ids_responsable: Collection[UUID],
) -> list[str]:
    actions = {
        *permissions.authorized_actions_organisme(
            role,
            utilisateur=utilisateur,
            organisme_id=organisme_id,
            organisme_ids_responsable=organisme_ids_responsable,
        ),
        *permissions.authorized_actions_staff_organisme(utilisateur),
    }
    return [action.value for action in PermissionAction if action in actions]


def authorized_actions_of_recrutement(
    organisme_role: AgentOrganismeRole,
    recrutement_role: str | None,
) -> list[str]:
    return [
        action.value
        for action in permissions.authorized_actions_recrutement(
            organisme_role,
            recrutement_role=(
                AgentRecrutementRole(recrutement_role) if recrutement_role else None
            ),
        )
    ]


def authorized_actions_of_etapes(
    categories: Sequence[CategorieEtapeRecrutement],
    *,
    action: PermissionAction,
    organisme_id: UUID,
    utilisateur: UserModel,
    recrutement_id: UUID | None = None,
    nb_candidatures: Sequence[int] | None = None,
) -> list[list[str]]:
    try:
        permissions.authorize(
            action=action,
            utilisateur=utilisateur,
            organisme_id=organisme_id,
            recrutement_id=recrutement_id,
        )
    except (OrganismePermissionError, OperationOrganismeRefusee):
        return [[] for _ in categories]
    en_cours = categories.count(CategorieEtapeRecrutement.EN_COURS)
    nb_candidatures = nb_candidatures or [0] * len(categories)
    return [
        [
            etape_action.value
            for etape_action in categorie.actions
            if not (
                etape_action == EtapeAction.DELETE_ETAPE
                and (en_cours == 1 or nb_candidats)
            )
        ]
        for categorie, nb_candidats in zip(categories, nb_candidatures, strict=True)
    ]


def authorized_actions_of_offre(
    status: OfferStatus,
    offre_role: AgentOffreRole,
    *,
    uploaded: bool,
    gestion_ats: bool | None,
) -> list[str]:
    actions = [OffreAction.CONSULTER]
    read_only = uploaded and not gestion_ats
    if not read_only and offre_role != AgentOffreRole.LECTEUR:
        actions.extend(_ACTIONS_ADDED_BY_REDACTEUR[status])
        if offre_role == AgentOffreRole.PUBLICATEUR:
            actions.extend(_ACTIONS_ADDED_BY_PUBLICATEUR[status])
    if uploaded:
        actions = [action for action in actions if action != OffreAction.DUPLIQUER]
    return [action.value for action in actions]


def _offre_role_of(organisme_id: UUID, utilisateur: UserModel) -> AgentOffreRole:
    if utilisateur.is_staff:
        return AgentOffreRole.PUBLICATEUR
    liaison = (
        OrganismeAgentModel.objects.by_organisme_and_agent(
            organisme_id, utilisateur.username
        )
        .values_list("role", "offre_role")
        .first()
    )
    role, offre_role = liaison or (None, AgentOffreRole.LECTEUR.value)
    if role == AgentOrganismeRole.SUPERVISEUR.value:
        return AgentOffreRole.PUBLICATEUR
    return AgentOffreRole(offre_role)


def set_offre_actions(
    offres: list[OfferModel], *, organisme_id: UUID, utilisateur: UserModel
) -> list[OfferModel]:
    offre_role = _offre_role_of(organisme_id, utilisateur)
    gestion_ats = (
        OrganismeModel.objects.by_id(organisme_id)
        .values_list("gestion_ats", flat=True)
        .first()
    )
    for offre in offres:
        offre.offre_actions = authorized_actions_of_offre(  # type: ignore[attr-defined]
            OfferStatus(offre.status),
            offre_role,
            uploaded=offre.source.type != SourceType.ATS,
            gestion_ats=gestion_ats,
        )
    return offres


def set_recrutement_authorized_actions(recrutement: RecrutementModel) -> None:
    recrutement.authorized_actions = authorized_actions_of_recrutement(  # type: ignore[attr-defined]
        AgentOrganismeRole(recrutement.organisme_role),  # type: ignore[attr-defined]
        recrutement.recrutement_role,  # type: ignore[attr-defined]
    )


def set_etape_actions_of_organisme(
    organisme: OrganismeModel, *, utilisateur: UserModel
) -> None:
    etapes = organisme.etapes or []
    actions = authorized_actions_of_etapes(
        [CategorieEtapeRecrutement(etape["categorie"]) for etape in etapes],
        action=PermissionAction.UPDATE_ORGANISME_STEPS,
        organisme_id=organisme.id,
        utilisateur=utilisateur,
    )
    organisme.etapes_with_actions = [
        {**etape, "etape_actions": etape_actions}
        for etape, etape_actions in zip(etapes, actions, strict=True)
    ]


def set_etape_actions_of_recrutement(
    etapes: Sequence[EtapeModel],
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    utilisateur: UserModel,
) -> None:
    actions = authorized_actions_of_etapes(
        [CategorieEtapeRecrutement(etape.categorie) for etape in etapes],
        action=PermissionAction.UPDATE_RECRUTEMENT_ETAPES,
        organisme_id=organisme_id,
        utilisateur=utilisateur,
        recrutement_id=recrutement_id,
        nb_candidatures=[
            etape.nb_candidatures  # type: ignore[attr-defined]
            for etape in etapes
        ],
    )
    for etape, etape_actions in zip(etapes, actions, strict=True):
        etape.etape_actions = etape_actions  # type: ignore[attr-defined]
