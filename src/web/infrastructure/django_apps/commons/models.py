import logging
import uuid
from collections.abc import Collection
from uuid import UUID

from django.core.serializers.json import DjangoJSONEncoder
from django.db import models, transaction
from django.db.models import (
    BooleanField,
    Case,
    CharField,
    Exists,
    OuterRef,
    Q,
    Subquery,
    UUIDField,
    Value,
    When,
)
from django.db.models.fields.json import KeyTextTransform
from django.db.models.functions import Cast, Coalesce
from django.utils import timezone

from config.logger_names import LoggerName
from infrastructure.django_apps.candidate.models.document import DocumentModel
from infrastructure.django_apps.commons.enums import (
    ACTIONS_BY_EVENT_TYPE,
    ActorType,
    AuditAction,
    AuditDetailType,
    AuditEventType,
    AuditRelatedType,
    Canal,
    ObjectType,
    Resultat,
)
from infrastructure.django_apps.messagerie.models import ConversationModel
from infrastructure.django_apps.recruteur.models.note import NoteModel
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.django_apps.users.models import UserModel
from infrastructure.django_apps.utils.ip import IPAddressInput, parse_ip
from infrastructure.django_apps.utils.models import BaseDatedModel

logger = logging.getLogger(LoggerName.IDENTITE)


class StatSnapshotModel(models.Model):
    pk = models.CompositePrimaryKey("date", "metric_name")
    date = models.DateField()
    metric_name = models.CharField(max_length=255)
    metric_value = models.BigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "stat_snapshots"
        verbose_name = "Stat Snapshot"
        verbose_name_plural = "Stat Snapshots"
        ordering = ["-date"]


class AuditLogQuerySet(models.QuerySet):
    def by_candidature(self, candidature_id: UUID) -> "AuditLogQuerySet":
        return self.filter(
            object_type=ObjectType.CANDIDATURE, object_id=candidature_id
        ).order_by("-occurred_at", "-id")

    def by_recrutement(self, object_ids: models.QuerySet) -> "AuditLogQuerySet":
        return (
            self.filter(
                object_type__in=[ObjectType.RECRUTEMENT, ObjectType.CANDIDATURE],
                object_id__in=object_ids,
            )
            .exclude(
                action__in=[
                    AuditAction.CANDIDATURES_ETAPE_CHANGED,
                    AuditAction.RECRUTEMENT_ETAPES_UPDATED,
                ]
            )
            .order_by("-occurred_at", "-id")
        )

    def by_offre(self, offre_id: UUID) -> "AuditLogQuerySet":
        return self.filter(object_type=ObjectType.OFFRE, object_id=offre_id).order_by(
            "-occurred_at", "-id"
        )

    def by_organisme(
        self, object_ids: models.QuerySet, offre_ids: models.QuerySet
    ) -> "AuditLogQuerySet":
        # A recrutement shares its offre's id: select each object type separately.
        organisme_logs = self.model.objects.filter(
            object_type__in=[ObjectType.ORGANISME, ObjectType.RECRUTEMENT],
            object_id__in=object_ids,
        )
        offre_logs = self.model.objects.filter(
            object_type=ObjectType.OFFRE, object_id__in=offre_ids
        )
        return (
            self.filter(
                pk__in=organisme_logs.values("pk").union(
                    offre_logs.values("pk"), all=True
                )
            )
            .exclude(
                action__in=[
                    AuditAction.ORGANISME_AGENTS_LISTED,
                    AuditAction.ORGANISME_ETAPES_UPDATED,
                    AuditAction.CANDIDATURES_ETAPE_CHANGED,
                    AuditAction.RECRUTEMENT_ETAPES_UPDATED,
                ]
            )
            .order_by("-occurred_at", "-id")
        )

    def of_event_types(
        self, event_types: Collection[AuditEventType]
    ) -> "AuditLogQuerySet":
        actions = [a for t in event_types for a in ACTIONS_BY_EVENT_TYPE[t]]
        return self.filter(action__in=actions)

    def without_personal_notes(self) -> "AuditLogQuerySet":
        return self.exclude(
            Q(details__contains={"type": AuditDetailType.NOTE})
            & self._on_personal_note("id")
        ).exclude(
            Q(details__contains={"related_type": AuditRelatedType.NOTE})
            & self._on_personal_note("related_id")
        )

    def note_tags_visible_to(self, agent_id) -> "AuditLogQuerySet":
        own_note = NoteModel.objects.filter(
            id=self._details_uuid("related_id"), publie_par_id=agent_id
        )
        return self.exclude(
            Q(details__contains={"related_type": AuditRelatedType.NOTE})
            & self._on_personal_note("related_id")
            & ~Exists(own_note)
        )

    def with_actor_names(self) -> "AuditLogQuerySet":
        actor = UserModel.objects.filter(username=OuterRef("actor_id"))
        return self.annotate(
            utilisateur_prenom=Coalesce(
                Subquery(actor.values("first_name")[:1]), Value("")
            ),
            utilisateur_nom=Coalesce(
                Subquery(actor.values("last_name")[:1]), Value("")
            ),
        )

    def with_candidat_names(self) -> "AuditLogQuerySet":
        candidat = UserModel.objects.filter(
            profil_candidat__candidatures__id=OuterRef("object_id")
        )
        return self.annotate(
            candidat_prenom=Coalesce(
                Subquery(candidat.values("first_name")[:1]), Value("")
            ),
            candidat_nom=Coalesce(
                Subquery(candidat.values("last_name")[:1]), Value("")
            ),
        )

    def without_candidat_names(self) -> "AuditLogQuerySet":
        return self.annotate(candidat_prenom=Value(""), candidat_nom=Value(""))

    def with_member_names(self) -> "AuditLogQuerySet":
        return self.annotate(
            membre_prenom=self._member_name("first_name"),
            membre_nom=self._member_name("last_name"),
        )

    def with_document_names(self) -> "AuditLogQuerySet":
        document = DocumentModel.objects.filter(id=self._details_uuid("id"))
        return self.annotate(
            document_name=Coalesce(
                Case(
                    When(
                        details__type=AuditDetailType.DOCUMENT,
                        then=Subquery(document.values("nom_original")[:1]),
                    ),
                    output_field=CharField(),
                ),
                Value(""),
            )
        )

    def with_conversation_subjects(self) -> "AuditLogQuerySet":
        conversation_by_id = ConversationModel.objects.filter(
            id=self._details_uuid("id")
        )
        conversation = ConversationModel.objects.filter(
            id=self._details_uuid("related_id")
        )
        return self.annotate(
            conversation_subject=Coalesce(
                Case(
                    When(
                        details__type=AuditDetailType.CONVERSATION,
                        then=Subquery(conversation_by_id.values("objet")[:1]),
                    ),
                    When(
                        details__related_type=AuditRelatedType.CONVERSATION,
                        then=Subquery(conversation.values("objet")[:1]),
                    ),
                    output_field=CharField(),
                ),
                Value(""),
            )
        )

    def with_recrutement_titles(self) -> "AuditLogQuerySet":
        recrutement = RecrutementModel.objects.filter(pk=OuterRef("object_id"))
        return self.annotate(
            recrutement_title=self._title_of(
                ObjectType.RECRUTEMENT, recrutement.values("offre__title")
            )
        )

    def without_recrutement_titles(self) -> "AuditLogQuerySet":
        return self.annotate(recrutement_title=Value(""))

    def with_offre_titles(self) -> "AuditLogQuerySet":
        offre = OfferModel.objects.filter(pk=OuterRef("object_id"))
        return self.annotate(
            offre_title=self._title_of(ObjectType.OFFRE, offre.values("title"))
        )

    def without_offre_titles(self) -> "AuditLogQuerySet":
        return self.annotate(offre_title=Value(""))

    def with_note_access(self, agent_id) -> "AuditLogQuerySet":
        notes = NoteModel.objects.active().visibles_par(agent_id)
        return self.annotate(
            is_note_accessible=Case(
                When(
                    details__type=AuditDetailType.NOTE,
                    then=Exists(notes.filter(id=self._details_uuid("id"))),
                ),
                When(
                    details__related_type=AuditRelatedType.NOTE,
                    then=Exists(notes.filter(id=self._details_uuid("related_id"))),
                ),
                default=Value(False),
                output_field=BooleanField(),
            )
        )

    def without_note_access(self) -> "AuditLogQuerySet":
        return self.annotate(is_note_accessible=Value(False))

    @staticmethod
    def _title_of(object_type: ObjectType, titles: models.QuerySet) -> Case:
        return Case(
            When(
                object_type=object_type,
                then=Coalesce(Subquery(titles[:1]), Value("")),
            ),
            default=Value(""),
            output_field=CharField(),
        )

    @staticmethod
    def _details_uuid(key: str) -> Cast:
        return Cast(KeyTextTransform(key, OuterRef("details")), UUIDField())

    @staticmethod
    def _on_personal_note(key: str) -> Q:
        team_note = NoteModel.objects.filter(
            id=AuditLogQuerySet._details_uuid(key), est_privee=False
        )
        return Q(details__contains={"is_private": True}) | Q(
            ~Q(details__has_key="is_private"), ~Exists(team_note)
        )

    @staticmethod
    def _member_name(field: str) -> Coalesce:
        def lookup(key: str) -> Subquery:
            member = UserModel.objects.filter(
                username=AuditLogQuerySet._details_uuid(key)
            )
            return Subquery(member.values(field)[:1])

        return Coalesce(
            Case(
                When(details__type=AuditDetailType.AGENT, then=lookup("id")),
                When(
                    details__related_type=AuditRelatedType.AGENT,
                    then=lookup("related_id"),
                ),
                output_field=CharField(),
            ),
            Value(""),
        )


class AuditLogModel(BaseDatedModel):
    event_id = models.UUIDField(db_index=True, null=True)
    occurred_at = models.DateTimeField()
    actor_id = models.UUIDField(null=True)
    actor_type = models.CharField(max_length=10, choices=ActorType.choices)
    action = models.CharField(max_length=255, choices=AuditAction.choices)
    object_type = models.CharField(max_length=20, choices=ObjectType.choices)
    object_id = models.UUIDField()
    details = models.JSONField(default=dict, blank=True, encoder=DjangoJSONEncoder)

    objects = AuditLogQuerySet.as_manager()

    class Meta:
        db_table = "audit_logs"
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"
        ordering = ["-occurred_at"]
        indexes = [
            models.Index(
                fields=["object_type", "object_id", "-occurred_at"],
                name="audit_logs_object_idx",
            ),
            models.Index(fields=["actor_id"], name="audit_logs_actor_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(object_type__in=ObjectType.values),
                name="audit_logs_object_type_valid",
            ),
            models.CheckConstraint(
                condition=Q(actor_type__in=ActorType.values),
                name="audit_logs_actor_type_valid",
            ),
            models.CheckConstraint(
                condition=Q(actor_type=ActorType.SYSTEM, actor_id__isnull=True)
                | (~Q(actor_type=ActorType.SYSTEM) & Q(actor_id__isnull=False)),
                name="audit_logs_actor_id_matches_type",
            ),
        ]


class AuditLoginLogQuerySet(models.QuerySet):
    def record_attempt(
        self,
        *,
        canal: Canal,
        resultat: Resultat,
        utilisateur_id: UUID | None = None,
        ip_address: IPAddressInput | None = None,
    ) -> None:
        parsed_ip = parse_ip(ip_address)
        if ip_address and parsed_ip is None:
            logger.warning("Unparseable client IP in login audit.")
        try:
            with transaction.atomic():
                self.create(
                    canal=canal,
                    resultat=resultat,
                    utilisateur_id=utilisateur_id,
                    ip_address=parsed_ip,
                )
        except Exception as e:
            logger.error("Failed to record login attempt: %s", type(e).__name__)


class AuditLoginLogModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    occurred_at = models.DateTimeField(default=timezone.now, db_index=True)
    utilisateur_id = models.UUIDField(null=True, blank=True, db_index=True)
    canal = models.CharField(max_length=20, choices=Canal.choices)
    resultat = models.CharField(max_length=10, choices=Resultat.choices)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    objects = AuditLoginLogQuerySet.as_manager()

    class Meta:
        db_table = "audit_login_logs"
        ordering = ["-occurred_at"]
        constraints = [
            models.CheckConstraint(
                condition=~Q(resultat=Resultat.SUCCES)
                | Q(utilisateur_id__isnull=False)
                | Q(canal=Canal.APIKEY),
                name="audit_login_logs_succes_has_user",
            ),
        ]

    def __str__(self):
        return f"{self.canal} {self.resultat} {self.occurred_at:%Y-%m-%d %H:%M:%S}"
