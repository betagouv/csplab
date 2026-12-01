from django.core.serializers.json import DjangoJSONEncoder
from django.db import migrations, models

DIRECT_OBJECT_TYPES = {
    "candidature": ("Candidature", "CandidatureRecruteur"),
    "organisme": ("Organisme", "OrganismeRecruteur"),
    "recrutement": ("Recrutement",),
    "utilisateur": ("Utilisateur", "Agent", "Candidat"),
}

CANDIDAT_ACTIONS = (
    "DossierCandidatureInitialise",
    "CandidatureSoumise",
    "ProfilCandidatCree",
)

TAG_ACTIONS_BY_KIND = [
    (("Candidature", "CandidatureRecruteur"), "Candidature"),
    (("Note",), "Note"),
    (("RecrutementAgent",), "AgentRecrutement"),
]

CANDIDAT_MESSAGES_STATEMENT = """
    UPDATE audit_logs AS a
    SET actor_type = 'candidat'
    FROM message AS m
    JOIN conversation AS c ON c.id = m.conversation_id
    JOIN candidature AS ca ON ca.id = c.candidature_id
    WHERE a.object_type = 'Message'
      AND a.object_id = m.id
      AND a.actor_id = ca.candidat_id
"""

JOINED_STATEMENTS = [
    """
    UPDATE audit_logs AS a
    SET object_type = 'candidature', object_id = n.candidature_id,
        details = CASE
            WHEN a.action IN ('NoteEtiquettePosee', 'NoteEtiquetteRetiree')
            THEN jsonb_build_object(
                'type', 'tag',
                'related_type', 'note',
                'related_id', a.object_id::text
            )
            ELSE jsonb_build_object('type', 'note', 'id', a.object_id::text)
        END
    FROM note AS n
    WHERE a.object_type = 'Note' AND a.object_id = n.id
    """,
    """
    UPDATE audit_logs AS a
    SET object_type = 'candidature', object_id = c.candidature_id,
        details = jsonb_build_object(
            'type', 'conversation', 'id', a.object_id::text
        )
    FROM conversation AS c
    WHERE a.object_type = 'Conversation' AND a.object_id = c.id
    """,
    """
    UPDATE audit_logs AS a
    SET object_type = 'candidature', object_id = c.candidature_id,
        details = jsonb_build_object(
            'type', 'message',
            'id', a.object_id::text,
            'related_type', 'conversation',
            'related_id', c.id::text
        )
    FROM message AS m
    JOIN conversation AS c ON c.id = m.conversation_id
    WHERE a.object_type = 'Message' AND a.object_id = m.id
    """,
    """
    UPDATE audit_logs AS a
    SET object_type = 'organisme', object_id = t.organisme_id,
        details = jsonb_build_object(
            'type', 'tag', 'id', a.object_id::text, 'name', t.name
        )
    FROM tag AS t
    WHERE a.object_type = 'Tag' AND a.object_id = t.id
    """,
    """
    UPDATE audit_logs AS a
    SET object_type = 'recrutement', object_id = e.recrutement_id,
        details = jsonb_build_object(
            'type', 'etape', 'id', a.object_id::text, 'name', e.nom
        )
    FROM etape_recrutement AS e
    WHERE a.object_type = 'EtapeRecrutement' AND a.object_id = e.id
    """,
    """
    UPDATE audit_logs AS a
    SET object_type = 'organisme', object_id = o.id,
        details = jsonb_build_object(
            'type', 'etape',
            'id', a.object_id::text,
            'name', (
                SELECT elem->>'nom'
                FROM jsonb_array_elements(o.etapes::jsonb) AS elem
                WHERE elem->>'entity_id' = a.object_id::text
                LIMIT 1
            )
        )
    FROM organisme AS o
    WHERE a.object_type = 'EtapeRecrutement'
      AND o.etapes::jsonb @> jsonb_build_array(
          jsonb_build_object('entity_id', a.object_id::text)
      )
    """,
    """
    UPDATE audit_logs AS a
    SET object_type = 'recrutement'
    FROM recrutement AS r
    WHERE a.object_type = 'RecrutementAgent' AND a.object_id = r.id
    """,
]

LEGACY_STATEMENT = """
    UPDATE audit_logs
    SET details = jsonb_build_object('ressource_kind', object_type),
        object_type = 'legacy'
    WHERE object_type NOT IN (
        'organisme', 'recrutement', 'candidature', 'utilisateur'
    )
"""


def backfill_object_type(apps, schema_editor):
    audit_log = apps.get_model("commons", "AuditLogModel")
    audit_log.objects.filter(action__in=CANDIDAT_ACTIONS).update(actor_type="candidat")
    schema_editor.execute(CANDIDAT_MESSAGES_STATEMENT)
    for kinds, prefix in TAG_ACTIONS_BY_KIND:
        for suffix in ("Posee", "Retiree"):
            audit_log.objects.filter(
                object_type__in=kinds, action=f"Etiquette{suffix}"
            ).update(action=f"{prefix}Etiquette{suffix}")
    for object_type, kinds in DIRECT_OBJECT_TYPES.items():
        audit_log.objects.filter(object_type__in=kinds).update(object_type=object_type)
    for statement in JOINED_STATEMENTS:
        schema_editor.execute(statement)
    schema_editor.execute(LEGACY_STATEMENT)


class Migration(migrations.Migration):
    dependencies = [
        ("commons", "0004_rename_metrics_to_french"),
        ("candidate", "0012_remplace_motif_refus_disponibilite"),
        ("messagerie", "0001_initial"),
        ("recruteur", "0015_unaccent_extension"),
        ("tag", "0002_tag_color_rouge"),
    ]

    operations = [
        migrations.RemoveIndex(
            model_name="auditlogmodel",
            name="audit_logs_ressource_idx",
        ),
        migrations.RemoveIndex(
            model_name="auditlogmodel",
            name="audit_logs_utilisateur_idx",
        ),
        migrations.RenameField(
            model_name="auditlogmodel",
            old_name="utilisateur_id",
            new_name="actor_id",
        ),
        migrations.RenameField(
            model_name="auditlogmodel",
            old_name="event_name",
            new_name="action",
        ),
        migrations.RenameField(
            model_name="auditlogmodel",
            old_name="ressource_kind",
            new_name="object_type",
        ),
        migrations.RenameField(
            model_name="auditlogmodel",
            old_name="ressource_id",
            new_name="object_id",
        ),
        migrations.AddField(
            model_name="auditlogmodel",
            name="actor_type",
            field=models.CharField(
                choices=[("agent", "Agent"), ("candidat", "Candidat")],
                default="agent",
                max_length=10,
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="auditlogmodel",
            name="details",
            field=models.JSONField(blank=True, default=dict, encoder=DjangoJSONEncoder),
        ),
        migrations.RunPython(
            backfill_object_type, migrations.RunPython.noop, elidable=True
        ),
        migrations.AlterField(
            model_name="auditlogmodel",
            name="action",
            field=models.CharField(
                choices=[
                    ("NoteAjoutee", "Note ajoutée"),
                    ("NoteEditee", "Note modifiée"),
                    ("NotePartagee", "Note partagée"),
                    ("NoteSupprimee", "Note supprimée"),
                    (
                        "CandidatureEtiquettePosee",
                        "Étiquette posée sur la candidature",
                    ),
                    (
                        "CandidatureEtiquetteRetiree",
                        "Étiquette retirée de la candidature",
                    ),
                    ("NoteEtiquettePosee", "Étiquette posée sur la note"),
                    ("NoteEtiquetteRetiree", "Étiquette retirée de la note"),
                    (
                        "AgentRecrutementEtiquettePosee",
                        "Étiquette posée sur un agent du recrutement",
                    ),
                    (
                        "AgentRecrutementEtiquetteRetiree",
                        "Étiquette retirée d'un agent du recrutement",
                    ),
                    ("TagCree", "Étiquette créée"),
                    ("TagModifie", "Étiquette modifiée"),
                    ("TagSupprime", "Étiquette supprimée"),
                    ("ConversationCreee", "Conversation créée"),
                    ("MessageCree", "Message créé"),
                    ("CandidatureEtapeModifiee", "Étape de la candidature modifiée"),
                    (
                        "EtapeCandidaturesChangees",
                        "Étape de plusieurs candidatures modifiée",
                    ),
                    ("MotifRefusModifie", "Motif de refus modifié"),
                    (
                        "DossierCandidatureInitialise",
                        "Dossier de candidature initialisé",
                    ),
                    ("CandidatureSoumise", "Candidature soumise"),
                    ("EtapeAjoutee", "Étape ajoutée"),
                    ("EtapeRenommee", "Étape renommée"),
                    ("EtapeReordonnee", "Étape réordonnée"),
                    ("EtapeSupprimee", "Étape supprimée"),
                    (
                        "RecrutementEtapesMisesAJour",
                        "Étapes du recrutement mises à jour",
                    ),
                    (
                        "RecrutementEtapesReinitialisees",
                        "Étapes du recrutement réinitialisées",
                    ),
                    ("AgentRecrutementAjoute", "Agent ajouté au recrutement"),
                    ("AgentRecrutementReintegre", "Agent réintégré au recrutement"),
                    ("AgentRecrutementModifie", "Agent du recrutement modifié"),
                    (
                        "AgentRecrutementRoleModifie",
                        "Rôle de l'agent dans le recrutement modifié",
                    ),
                    ("AgentRecrutementRevoque", "Agent retiré du recrutement"),
                    ("OrganismeCree", "Organisme créé"),
                    ("OrganismeModifie", "Organisme modifié"),
                    (
                        "OrganismeEtapesInitialises",
                        "Étapes de l'organisme initialisées",
                    ),
                    ("OrganismeEtapesMisesAJour", "Étapes de l'organisme mises à jour"),
                    ("OrganismeAgentsConsultes", "Agents de l'organisme consultés"),
                    ("AgentOrganismeRoleAttache", "Agent rattaché à l'organisme"),
                    (
                        "AgentOrganismeRoleModifie",
                        "Rôle de l'agent dans l'organisme modifié",
                    ),
                    ("AgentOrganismeRoleRevoque", "Agent retiré de l'organisme"),
                    ("ProfilAgentCree", "Profil agent créé"),
                    ("ProfilCandidatCree", "Profil candidat créé"),
                    ("CompteApiDesactive", "Compte API désactivé"),
                    ("JetonsApiRevoques", "Jetons API révoqués"),
                ],
                max_length=255,
            ),
        ),
        migrations.AlterField(
            model_name="auditlogmodel",
            name="object_type",
            field=models.CharField(
                choices=[
                    ("organisme", "Organisme"),
                    ("recrutement", "Recrutement"),
                    ("candidature", "Candidature"),
                    ("utilisateur", "Utilisateur"),
                    ("legacy", "Ancien journal"),
                ],
                max_length=20,
            ),
        ),
        migrations.AddIndex(
            model_name="auditlogmodel",
            index=models.Index(
                fields=["object_type", "object_id", "-occurred_at"],
                name="audit_logs_object_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="auditlogmodel",
            index=models.Index(fields=["actor_id"], name="audit_logs_actor_idx"),
        ),
        migrations.AddConstraint(
            model_name="auditlogmodel",
            constraint=models.CheckConstraint(
                condition=models.Q(
                    object_type__in=[
                        "organisme",
                        "recrutement",
                        "candidature",
                        "utilisateur",
                        "legacy",
                    ]
                ),
                name="audit_logs_object_type_valid",
            ),
        ),
        migrations.AddConstraint(
            model_name="auditlogmodel",
            constraint=models.CheckConstraint(
                condition=models.Q(actor_type__in=["agent", "candidat"]),
                name="audit_logs_actor_type_valid",
            ),
        ),
    ]
