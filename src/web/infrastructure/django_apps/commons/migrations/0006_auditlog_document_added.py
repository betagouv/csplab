from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("commons", "0005_auditlog_object_scope"),
    ]

    operations = [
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
                    ("DocumentAjoute", "Document ajouté"),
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
    ]
