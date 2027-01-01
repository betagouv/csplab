from django.db import models


class Canal(models.TextChoices):
    ADMIN = "admin", "Admin Django"
    JWT = "jwt", "API (JWT)"
    APIKEY = "apikey", "API (clé d'API)"
    PROCONNECT = "proconnect", "ProConnect"


class Resultat(models.TextChoices):
    SUCCES = "succes", "Succès"
    ECHEC = "echec", "Échec"


class ActorType(models.TextChoices):
    AGENT = "agent", "Agent"
    CANDIDAT = "candidat", "Candidat"
    SYSTEM = "systeme", "Système"


class ObjectType(models.TextChoices):
    ORGANISME = "organisme", "Organisme"
    RECRUTEMENT = "recrutement", "Recrutement"
    CANDIDATURE = "candidature", "Candidature"
    OFFRE = "offre", "Offre"
    USER = "utilisateur", "Utilisateur"
    LEGACY = "legacy", "Ancien journal"


# TODO(#2058): translate the values to English and harmonize their naming
# (e.g. CandidatureEtapeModifiee / EtapeCandidaturesChangees) in one data migration.
class AuditAction(models.TextChoices):
    NOTE_ADDED = "NoteAjoutee", "Note ajoutée"
    NOTE_EDITED = "NoteEditee", "Note modifiée"
    NOTE_SHARED = "NotePartagee", "Note partagée"
    NOTE_UNSHARED = "NoteUnshared", "Note rendue personnelle"
    NOTE_DELETED = "NoteSupprimee", "Note supprimée"
    CANDIDATURE_TAG_ATTACHED = (
        "CandidatureEtiquettePosee",
        "Étiquette posée sur la candidature",
    )
    CANDIDATURE_TAG_DETACHED = (
        "CandidatureEtiquetteRetiree",
        "Étiquette retirée de la candidature",
    )
    NOTE_TAG_ATTACHED = "NoteEtiquettePosee", "Étiquette posée sur la note"
    NOTE_TAG_DETACHED = "NoteEtiquetteRetiree", "Étiquette retirée de la note"
    RECRUTEMENT_AGENT_TAG_ATTACHED = (
        "AgentRecrutementEtiquettePosee",
        "Étiquette posée sur un agent du recrutement",
    )
    RECRUTEMENT_AGENT_TAG_DETACHED = (
        "AgentRecrutementEtiquetteRetiree",
        "Étiquette retirée d'un agent du recrutement",
    )
    TAG_CREATED = "TagCree", "Étiquette créée"
    TAG_UPDATED = "TagModifie", "Étiquette modifiée"
    TAG_DELETED = "TagSupprime", "Étiquette supprimée"
    CONVERSATION_CREATED = "ConversationCreee", "Conversation créée"
    MESSAGE_CREATED = "MessageCree", "Message créé"
    DOCUMENT_ADDED = "DocumentAjoute", "Document ajouté"
    CANDIDATURE_ETAPE_CHANGED = (
        "CandidatureEtapeModifiee",
        "Étape de la candidature modifiée",
    )
    CANDIDATURES_ETAPE_CHANGED = (
        "EtapeCandidaturesChangees",
        "Étape de plusieurs candidatures modifiée",
    )
    MOTIF_REFUS_UPDATED = "MotifRefusModifie", "Motif de refus modifié"
    ETAPE_ADDED = "EtapeAjoutee", "Étape ajoutée"
    ETAPE_RENAMED = "EtapeRenommee", "Étape renommée"
    ETAPE_REORDERED = "EtapeReordonnee", "Étape réordonnée"
    ETAPE_DELETED = "EtapeSupprimee", "Étape supprimée"
    RECRUTEMENT_ETAPES_UPDATED = (
        "RecrutementEtapesMisesAJour",
        "Étapes du recrutement mises à jour",
    )
    RECRUTEMENT_ETAPES_RESET = (
        "RecrutementEtapesReinitialisees",
        "Étapes du recrutement réinitialisées",
    )
    RECRUTEMENT_AGENT_ADDED = "AgentRecrutementAjoute", "Agent ajouté au recrutement"
    RECRUTEMENT_AGENT_REINSTATED = (
        "AgentRecrutementReintegre",
        "Agent réintégré au recrutement",
    )
    RECRUTEMENT_AGENT_UPDATED = (
        "AgentRecrutementModifie",
        "Agent du recrutement modifié",
    )
    RECRUTEMENT_AGENT_ROLE_UPDATED = (
        "AgentRecrutementRoleModifie",
        "Rôle de l'agent dans le recrutement modifié",
    )
    RECRUTEMENT_AGENT_REVOKED = (
        "AgentRecrutementRevoque",
        "Agent retiré du recrutement",
    )
    ORGANISME_CREATED = "OrganismeCree", "Organisme créé"
    ORGANISME_UPDATED = "OrganismeModifie", "Organisme modifié"
    ORGANISME_ETAPES_INITIALIZED = (
        "OrganismeEtapesInitialises",
        "Étapes de l'organisme initialisées",
    )
    ORGANISME_ETAPES_UPDATED = (
        "OrganismeEtapesMisesAJour",
        "Étapes de l'organisme mises à jour",
    )
    ORGANISME_AGENTS_LISTED = (
        "OrganismeAgentsConsultes",
        "Agents de l'organisme consultés",
    )
    ORGANISME_AGENT_ATTACHED = (
        "AgentOrganismeRoleAttache",
        "Agent rattaché à l'organisme",
    )
    ORGANISME_AGENT_ROLE_UPDATED = (
        "AgentOrganismeRoleModifie",
        "Rôle de l'agent dans l'organisme modifié",
    )
    ORGANISME_AGENT_OFFRE_ROLE_UPDATED = (
        "AgentOrganismeRoleOffreModifie",
        "Rôle de l'agent sur les offres modifié",
    )
    ORGANISME_AGENT_REVOKED = (
        "AgentOrganismeRoleRevoque",
        "Agent retiré de l'organisme",
    )
    OFFRE_STATUS_CHANGED = "OffreStatutModifie", "Statut de l'offre modifié"
    AGENT_PROFILE_CREATED = "ProfilAgentCree", "Profil agent créé"
    CANDIDAT_PROFILE_CREATED = "ProfilCandidatCree", "Profil candidat créé"
    API_ACCOUNT_DEACTIVATED = "CompteApiDesactive", "Compte API désactivé"
    API_TOKENS_REVOKED = "JetonsApiRevoques", "Jetons API révoqués"


class AuditDetailType(models.TextChoices):
    TAG = "tag", "Étiquette"
    AGENT = "agent", "Membre"
    ETAPE = "etape", "Étape"
    NOTE = "note", "Note"
    MESSAGE = "message", "Message"
    DOCUMENT = "document", "Document"
    CONVERSATION = "conversation", "Conversation"


class AuditRelatedType(models.TextChoices):
    NOTE = "note", "Note"
    AGENT = "agent", "Membre"
    CONVERSATION = "conversation", "Conversation"
    MESSAGE = "message", "Message"


class AuditDetailCause(models.TextChoices):
    SUPPRESSION = "suppression", "Suppression de l'étiquette"
    REVOCATION = "revocation", "Révocation du membre"


class AuditChangedField(models.TextChoices):
    NAME = "nom", "Nom"
    VERSANT = "versant", "Versant"
    GESTION_ATS = "gestion_ats", "Gestion dans l'ATS"


class AuditEventType(models.TextChoices):
    CANDIDATURE_ETAPES = "candidature_etapes", "Étapes des candidatures"
    MESSAGES = "messages", "Messages"
    NOTES_DOCUMENTS = "notes_documents", "Notes et documents"
    TAGS = "tags", "Étiquettes"
    MEMBERS = "members", "Membres et accès"
    SETTINGS = "settings", "Paramétrage"


ACTIONS_BY_EVENT_TYPE: dict[AuditEventType, frozenset[AuditAction]] = {
    AuditEventType.CANDIDATURE_ETAPES: frozenset(
        {AuditAction.CANDIDATURE_ETAPE_CHANGED, AuditAction.MOTIF_REFUS_UPDATED}
    ),
    AuditEventType.MESSAGES: frozenset(
        {AuditAction.MESSAGE_CREATED, AuditAction.CONVERSATION_CREATED}
    ),
    AuditEventType.NOTES_DOCUMENTS: frozenset(
        {
            AuditAction.NOTE_ADDED,
            AuditAction.NOTE_EDITED,
            AuditAction.NOTE_SHARED,
            AuditAction.NOTE_UNSHARED,
            AuditAction.NOTE_DELETED,
            AuditAction.DOCUMENT_ADDED,
        }
    ),
    AuditEventType.TAGS: frozenset(
        {
            AuditAction.CANDIDATURE_TAG_ATTACHED,
            AuditAction.CANDIDATURE_TAG_DETACHED,
            AuditAction.NOTE_TAG_ATTACHED,
            AuditAction.NOTE_TAG_DETACHED,
            AuditAction.RECRUTEMENT_AGENT_TAG_ATTACHED,
            AuditAction.RECRUTEMENT_AGENT_TAG_DETACHED,
            AuditAction.TAG_CREATED,
            AuditAction.TAG_UPDATED,
            AuditAction.TAG_DELETED,
        }
    ),
    AuditEventType.MEMBERS: frozenset(
        {
            AuditAction.RECRUTEMENT_AGENT_ADDED,
            AuditAction.RECRUTEMENT_AGENT_REINSTATED,
            AuditAction.RECRUTEMENT_AGENT_UPDATED,
            AuditAction.RECRUTEMENT_AGENT_ROLE_UPDATED,
            AuditAction.RECRUTEMENT_AGENT_REVOKED,
            AuditAction.ORGANISME_AGENT_ATTACHED,
            AuditAction.ORGANISME_AGENT_ROLE_UPDATED,
            AuditAction.ORGANISME_AGENT_OFFRE_ROLE_UPDATED,
            AuditAction.ORGANISME_AGENT_REVOKED,
        }
    ),
    AuditEventType.SETTINGS: frozenset(
        {
            AuditAction.ETAPE_ADDED,
            AuditAction.ETAPE_RENAMED,
            AuditAction.ETAPE_REORDERED,
            AuditAction.ETAPE_DELETED,
            AuditAction.RECRUTEMENT_ETAPES_RESET,
            AuditAction.ORGANISME_ETAPES_INITIALIZED,
            AuditAction.ORGANISME_CREATED,
            AuditAction.ORGANISME_UPDATED,
        }
    ),
}


class Metric(models.TextChoices):
    PUBLISHED_OFFERS = "nb_offres_publiees", "Offres publiées"
    ARCHIVED_OFFERS = "nb_offres_archivees", "Offres archivées"
    RECEIVED_APPLICATIONS = "nb_candidatures_recues", "Candidatures reçues"
    WITHDRAWN_APPLICATIONS = "nb_candidatures_retirees", "Candidatures retirées"
    APPLICATIONS_TO_PROCESS = "nb_candidatures_a_traiter", "Candidatures à traiter"
    PROCESSED_APPLICATIONS = "nb_candidatures_traitees", "Candidatures traitées"
    APPLICATIONS_SHORTLISTED = (
        "nb_candidatures_au_dela_premier_tri",
        "Candidatures au-delà du premier tri",
    )
    REFUSED_APPLICATIONS = "nb_candidatures_refusees", "Candidatures refusées"
    SELECTED_APPLICATIONS = (
        "nb_candidatures_selectionnees",
        "Candidatures sélectionnées",
    )
    RECRUTEMENTS = "nb_recrutements", "Recrutements"
    OPEN_ORGANISMES = "nb_organismes_ouverts", "Organismes ouverts"
    ORGANISME_SUPERVISEURS = (
        "nb_membres_organisme_superviseur",
        "Membres d'organisme superviseurs",
    )
    ORGANISME_AGENTS = "nb_membres_organisme_agent", "Membres d'organisme agents"
    RECRUTEMENT_RESPONSABLES = (
        "nb_membres_recrutement_responsable",
        "Membres de recrutement responsables",
    )
    RECRUTEMENT_RECRUTEURS = (
        "nb_membres_recrutement_recruteur",
        "Membres de recrutement recruteurs",
    )
    RECRUTEMENT_CONTRIBUTEURS = (
        "nb_membres_recrutement_contributeur",
        "Membres de recrutement contributeurs",
    )
    CANDIDAT_ACCOUNTS = "nb_comptes_candidats", "Comptes candidats"
    TEAM_NOTES = "nb_notes_equipe", "Notes pour l'équipe"
    PERSONAL_NOTES = "nb_notes_personnelles", "Notes personnelles"
    SCREENED_APPLICATIONS_WITH_TEAM_NOTE = (
        "nb_candidatures_premier_tri_avec_note_equipe",
        "Candidatures au-delà du premier tri avec une note pour l'équipe",
    )
    TEAM_MESSAGES = "nb_messages_equipe", "Messages de l'équipe"
    CANDIDAT_MESSAGES = "nb_messages_candidats", "Messages des candidats"
    SCREENED_APPLICATIONS_WITH_TEAM_MESSAGE = (
        "nb_candidatures_premier_tri_avec_message_equipe",
        "Candidatures au-delà du premier tri avec un message de l'équipe",
    )
    CONVERSATIONS = "nb_conversations", "Conversations"
    APPLICATIONS_WITH_CONVERSATION = (
        "nb_candidatures_avec_conversation",
        "Candidatures avec au moins une conversation",
    )
    APPLICATIONS_WITH_SEVERAL_CONVERSATIONS = (
        "nb_candidatures_plusieurs_conversations",
        "Candidatures avec plusieurs conversations",
    )
    DOCUMENTS_ADDED_BY_MEMBER = (
        "nb_documents_ajoutes_par_membre",
        "Documents ajoutés par un membre",
    )
    CANDIDAT_ATTACHMENTS = (
        "nb_pieces_jointes_candidats",
        "Pièces jointes envoyées par les candidats",
    )
    SCREENED_APPLICATIONS_WITH_COMPLETED_FILE = (
        "nb_candidatures_premier_tri_dossier_complete",
        "Candidatures au-delà du premier tri au dossier complété dans l'outil",
    )
    TAGS = "nb_etiquettes", "Étiquettes"
    OLD_TAGS = (
        "nb_etiquettes_anciennes",
        "Étiquettes créées depuis plus de 30 jours",
    )
    OLD_UNUSED_TAGS = (
        "nb_etiquettes_anciennes_jamais_posees",
        "Étiquettes créées depuis plus de 30 jours et jamais posées",
    )
    TAGGED_APPLICATIONS = "nb_candidatures_etiquetees", "Candidatures étiquetées"
    TAGGED_NOTES = "nb_notes_etiquetees", "Notes étiquetées"
    MEMBERS_WITH_FUNCTION = (
        "nb_membres_recrutement_avec_fonction",
        "Membres de recrutement avec une fonction",
    )
    ORGANISMES_WITH_TAG = (
        "nb_organismes_avec_etiquette",
        "Organismes ouverts ayant créé une étiquette",
    )
    RECRUTEMENTS_WITHOUT_RESPONSABLE = (
        "nb_recrutements_sans_responsable",
        "Recrutements sans Responsable",
    )
    CUSTOM_PROCESS_ORGANISMES = (
        "nb_organismes_processus_personnalise",
        "Organismes ouverts au processus personnalisé",
    )
    CUSTOM_PROCESS_RECRUTEMENTS = (
        "nb_recrutements_processus_personnalise",
        "Recrutements au processus personnalisé",
    )
