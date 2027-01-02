from pathlib import Path

from drf_spectacular.utils import OpenApiExample

from config import api_docs

_API_DOCS_DIR = Path(__file__).resolve().parent.parent / "static" / "api"


def _api_doc_markdown(filename: str) -> str:
    doc = api_docs.read_api_doc(_API_DOCS_DIR / filename)
    return doc.partition("\n")[2].lstrip()


# Outside config/settings/ so documentation changes skip the ops CODEOWNERS review.
REDOC_SETTINGS = {
    "TITLE": "API CSPLab",
    "DESCRIPTION": (
        "API publique de CSPLab : offres d'emploi de la fonction publique et des "
        "établissements publics, métiers, organismes et concours."
    ),
    "TAGS": [
        {
            "name": "depreciations",
            "x-displayName": "Dépréciations à venir",
            "x-traitTag": True,
            # Description added by PublicSchemaView from changelog_api.d/.
        },
        {
            "name": "changelog",
            "x-displayName": "Derniers changements",
            "x-traitTag": True,
            # Description added by PublicSchemaView from changelog_api.d/.
        },
        {
            "name": "token",
            "x-displayName": "Authentification",
            "description": _api_doc_markdown("authentification_api.md"),
        },
        {
            "name": "concours",
            "x-displayName": "Concours",
            "description": "Import des concours à partir de fichiers CSV.",
        },
        {
            "name": "offres",
            "x-displayName": "Offres",
            "description": (
                "Offres d'emploi de la fonction publique et des établissements publics."
            ),
        },
        {
            "name": "metiers",
            "x-displayName": "Métiers",
            "description": "Métiers du répertoire des métiers de la fonction publique.",
        },
        {
            "name": "fake-ts",
            "x-displayName": "Simulation Talentsoft",
            "description": "Routes qui simulent l'API Talentsoft.",
        },
        {
            "name": "organismes",
            "x-displayName": "Organismes",
            "description": (
                "Organismes publics employeurs, issus des référentiels FINESS, GIPCDG "
                "et DILA."
            ),
        },
        {
            "name": "talentsoft_organisme",
            "x-displayName": "Organismes Talentsoft",
            "description": "Organismes au format Talentsoft.",
        },
        {
            "name": "documentation",
            "x-displayName": "Markdown, JSON et Atom",
            "description": (
                "Le changelog et le guide de l'API en formats bruts, pour les outils "
                "et les assistants IA. Routes publiques, sans authentification."
            ),
        },
        {
            "name": "contact",
            "x-displayName": "Aide et contact",
            "x-traitTag": True,
            "description": _api_doc_markdown("contact_api.md"),
        },
    ],
    # Menu groups in Redoc: a tag left out of every group is hidden.
    "EXTENSIONS_ROOT": {
        "x-tagGroups": [
            {"name": "Présentation", "tags": ["depreciations", "changelog", "contact"]},
            {
                "name": "Référence des routes",
                "tags": [
                    "token",
                    "offres",
                    "metiers",
                    "organismes",
                    "concours",
                    "fake-ts",
                    "talentsoft_organisme",
                ],
            },
            {"name": "Documentation en formats bruts", "tags": ["documentation"]},
        ]
    },
}

_EXAMPLE_SERVER_ERROR = OpenApiExample(
    "Error - unexpected server error",
    summary="Erreur serveur inattendue",
    description="Une erreur inattendue s'est produite côté serveur.",
    value={"error": "Unexpected error"},
    response_only=True,
    status_codes=["500"],
)

CONCOURS_UPLOAD_DESCRIPTION = (
    "Permet d'uploader un fichier CSV contenant des données de concours GRECO "
    "afin de les importer dans le système.\n\n"
    "**Format attendu :**\n"
    "- Encodage : UTF-8\n"
    "- Séparateur : point-virgule (`;`)\n\n"
    "**Colonnes obligatoires :**\n"
    "- `N° NOR` — identifiant unique de l'arrêté (utilisé comme clé d'upsert)\n"
    "- `Corps`\n"
    "- `Grade`\n"
    "- `Ministère`\n\n"
    "**Traitement :**\n"
    "- Validation ligne par ligne selon le schéma `ConcoursRowSchema`\n"
    "- Les lignes valides sont créées ou mises à jour (upsert par `N° NOR`)\n"
    "- Les lignes invalides sont ignorées et remontées dans `validation_errors`\n\n"
    "**Codes de retour :**\n"
    "- `201 Created` — au moins une ligne valide a été traitée avec succès\n"
    "- `400 Bad Request` — fichier absent, format invalide, ou aucune ligne valide\n"
    "- `401 Unauthorized` — authentification manquante ou invalide\n"
    "- `500 Internal Server Error` — erreur inattendue côté serveur"
)

CONCOURS_UPLOAD_EXAMPLES = [
    OpenApiExample(
        "Success - full import",
        summary="Toutes les lignes sont valides",
        description="Aucune erreur de validation, toutes les lignes ont été importées.",
        value={
            "status": "success",
            "message": "Successfully processed 5185 valid concours records",
            "total_rows": 5185,
            "valid_rows": 5185,
            "invalid_rows": 0,
            "created": 5185,
            "updated": 0,
            "validation_errors": None,
        },
        response_only=True,
        status_codes=["201"],
    ),
    OpenApiExample(
        "Success - partial import with errors",
        summary="Import partiel avec des lignes invalides",
        description=(
            "Certaines lignes ont échoué la validation mais les lignes valides "
            "ont quand même été persistées. Le champ `validation_errors` détaille "
            "chaque ligne rejetée."
        ),
        value={
            "status": "success",
            "message": "Successfully processed 5162 valid concours records",
            "total_rows": 5185,
            "valid_rows": 5162,
            "invalid_rows": 23,
            "created": 5100,
            "updated": 62,
            "validation_errors": [
                {"row": 4, "error": "Le champ 'Corps' est requis"},
                {"row": 17, "error": "Le champ 'Grade' est requis"},
                {
                    "row": 156,
                    "error": "Le champ 'date_ouverture' doit être au format JJ/MM/AAAA",
                },
            ],
        },
        response_only=True,
        status_codes=["201"],
    ),
    OpenApiExample(
        "Success - update only",
        summary="Mise à jour de concours existants",
        description="Toutes les lignes correspondent à des enregistrements existants",
        value={
            "status": "success",
            "message": "Successfully processed 120 valid concours records",
            "total_rows": 120,
            "valid_rows": 120,
            "invalid_rows": 0,
            "created": 0,
            "updated": 120,
            "validation_errors": None,
        },
        response_only=True,
        status_codes=["201"],
    ),
    OpenApiExample(
        "Error - no file provided",
        summary="Aucun fichier dans la requête",
        description="Le champ `file` est absent du corps de la requête multipart.",
        value={"error": "No file provided"},
        response_only=True,
        status_codes=["400"],
    ),
    OpenApiExample(
        "Error - wrong file type",
        summary="Fichier non CSV",
        description="Le fichier uploadé n'a pas l'extension `.csv`.",
        value={"error": "File must be a CSV"},
        response_only=True,
        status_codes=["400"],
    ),
    OpenApiExample(
        "Error - no valid rows",
        summary="Aucune ligne valide après validation",
        description=(
            "Toutes les lignes ont échoué la validation. "
            "Aucune donnée n'a été persistée."
        ),
        value={
            "error": "No valid rows found",
            "validation_errors": [
                {"row": 1, "error": "Le champ 'N° NOR' est requis"},
                {"row": 2, "error": "Le champ 'Corps' est requis"},
                {"row": 3, "error": "Le champ 'Grade' doit être >= 1"},
            ],
        },
        response_only=True,
        status_codes=["400"],
    ),
    OpenApiExample(
        "Error - malformed CSV",
        summary="Fichier CSV mal formé",
        description=(
            "Le fichier ne peut pas être parsé,"
            "vérifiez le séparateur (`;`) et l'encodage (UTF-8)."
        ),
        value={"error": "CSV parsing error"},
        response_only=True,
        status_codes=["400"],
    ),
    _EXAMPLE_SERVER_ERROR,
]

OFFERS_BY_SOURCE_DESCRIPTION = """
Retourne, paginée, la liste des offres d'emploi actives (non archivées) rattachées à
la source identifiée par son `uuid`. Une offre archivée n'est plus renvoyée ; renvoyée
à [`POST /api/v1/offres/creer_modifier`][creer_modifier],
elle est réactivée.

L'accès à une source non autorisée pour l'utilisateur authentifié renvoie une
erreur `403`.

[creer_modifier]: #tag/offres/operation/v1_offres_creer_modifier_create
"""

ARCHIVE_OFFER_DESCRIPTION = (
    "Archive une offre selon sa référence et l'identifiant de la source.\n\n"
    "**Corps de la requête :**\n"
    "- `reference` — référence de l'offre à archiver (ex. `2026-999999`)\n"
    "- `source_id` — identifiant de la source ayant émis la demande"
    " (ex. identifiant de l'instance Talentsoft)\n\n"
    "**Codes de retour :**\n"
    "- `200 OK` — l'offre a été archivée avec succès\n"
    "- `400 Bad Request` — corps de la requête invalide ou champ manquant\n"
    "- `401 Unauthorized` — authentification manquante ou invalide\n"
    "- `404 Not Found` — aucune offre trouvée pour cette référence"
)

ARCHIVE_OFFER_EXAMPLES = [
    OpenApiExample(
        "Success",
        summary="Offre archivée avec succès",
        description="L'offre correspondant à la référence a été archivée.",
        value={
            "reference": "2026-999999",
            "source_id": "12345678-1234-4234-b234-123456789abc",
        },
        request_only=True,
        status_codes=["200"],
    ),
    OpenApiExample(
        "Success",
        summary="Offre archivée avec succès",
        description="L'offre correspondant à la référence a été archivée.",
        value={"statut": "ok"},
        response_only=True,
        status_codes=["200"],
    ),
    OpenApiExample(
        "Error - missing field",
        summary="Champ obligatoire manquant",
        description="Le champ `reference` ou `source_id` est absent du corps.",
        value={"reference": ["This field is required."]},
        response_only=True,
        status_codes=["400"],
    ),
    OpenApiExample(
        "Error - not found",
        summary="Offre introuvable",
        description="Aucune offre ne correspond à la référence fournie.",
        value={"detail": "Offre introuvable."},
        response_only=True,
        status_codes=["404"],
    ),
]

LIST_OFFERS_DESCRIPTION = """
Retourne la liste des offres d'emploi de la fonction publique et des établissements
publics correspondant à une recherche selon les critères suivants :

- `actif` — candidature active / archivée
- `categorie` — une ou plusieurs catégories (ex. `A,B`) ; une offre est
  retournée si l'une de ses catégories en fait partie
- `versant` — un ou plusieurs versants (ex. `FPE,FPT`)
- `nature_offre` — une ou plusieurs natures d'offre (ex. `TITULAIRE_CONTRACTUEL`)
- `niveau_experience` — un ou plusieurs niveaux d'expérience (ex. `DEBUTANT,EXPERT`)
- `region` — un ou plusieurs codes région (ex. `11,84`)
- `departement` — un ou plusieurs codes département (ex. `75,69`)
- `pays` — un ou plusieurs codes pays alpha-3 (ex. `FRA,BEL`)
- `zone` — une ou plusieurs zones géographiques (ex. `EUROPE,ASIE`)
- `domaine` — un ou plusieurs codes de domaine fonctionnel (ex. `NUM,ACH`)
- `organisation` — un ou plusieurs codes d'organisme Talentsoft (`entityCode`),
  en incluant tous leurs organismes descendants. Répéter le paramètre pour
  filtrer sur plusieurs organismes (ex. `?organisation=ORG1&organisation=ORG2`).
- `debut_publication` — nombre de jours négatif pour ne retourner que les
  offres publiées au cours des N derniers jours (ex. `-7`)
- filtre géographique par rayon autour d'un point, les trois paramètres
  doivent être fournis ensemble :
  - `latitude` — latitude du point en degrés décimaux (entre -90 et 90)
  - `longitude` — longitude du point en degrés décimaux (entre -180 et 180)
  - `radius` — rayon de recherche en kilomètres (entier positif)
- `mots_cles` — recherche plein texte (en français) sur le titre,
  l'intitulé long, la mission, le profil, l'organisme, l'employeur et les
  compléments de l'offre

Les filtres à valeurs multiples acceptent une liste de valeurs séparées par une
virgule. Une valeur invalide pour l'un de ces filtres renvoie une erreur `400`.

L'en-tête `X-Fields` choisit les champs renvoyés pour chaque offre. Sans
`X-Fields`, les textes longs (`titre_long`, `mission`, `profil`, `employeur`,
`complements`, `conditions_exercice`, `descriptif_service`), `url_candidature`,
`criteres`, `date_creation` et `date_mise_a_jour` ne sont pas renvoyés, et
`conditions` ne contient que les salaires. `contacts` et `email_candidature` ne
sont jamais renvoyés par cette route.
"""

LIST_OFFERS_X_FIELDS_DESCRIPTION = (
    "Champs à renvoyer pour chaque offre, séparés par une virgule. Les accolades "
    "choisissent les sous-champs de `localisation`, `profession`, `criteres` et "
    "`conditions`, et `*` renvoie tous les champs. Exemple : "
    "`reference,titre,localisation{departement,pays},criteres{experience}`. "
    "Sans cet en-tête : `reference`, `source_id`, `titre`, `organisation`, "
    "`organisation_siret`, `versant`, `categories`, `nature_offre`, "
    "`type_contrat`, `vacance_poste`, `nombre_postes`, `profession`, `url_offre`, "
    "`gestion_ats`, `localisation`, "
    "`debut_publication`, `fin_publication`, `debut_contrat`, `fin_candidature`, "
    "`debut_vacance_poste`, `date_archivage` et "
    "`conditions{salaire_titulaire,salaire_contractuel}`. "
    "Un champ inconnu ou non exposé "
    "renvoie une erreur `400`."
)

_LIST_OFFERS_EXAMPLE_OFFER = {
    "reference": "2026-999999",
    "source_id": "12345678-1234-4234-b234-123456789abc",
    "titre": "Responsable de la Division des Affaires Financières H/F",
    "organisation": "Ecole Nationale Supérieure de Techniques Avancées (ENSTA)",
    "organisation_siret": "13001911300011",
    "versant": "FPE",
    "categories": ["A"],
    "nature_offre": "TITULAIRE_CONTRACTUEL",
    "type_contrat": "CDD ou CDI",
    "vacance_poste": "VACANT",
    "nombre_postes": 1,
    "profession": {
        "referentiel": "RMFPv2",
        "domaine": "FIN",
        "metier": "FIN001",
        "metier_libelle": "Responsable budgétaire",
    },
    "url_offre": "https://test.com/offre-emploi/2026-999999/",
    "gestion_ats": False,
    "localisation": [
        {
            "zone_geographique": "EU",
            "pays": "FRA",
            "region": "11",
            "departement": "91",
            "localisation_label": "Palaiseau",
            "latitude": 48.7144,
            "longitude": 2.2463,
        }
    ],
    "debut_publication": "2026-04-17T14:44:49.873000+00:00",
    "fin_publication": "2026-06-17T00:00:00+00:00",
    "debut_contrat": "2026-09-01T00:00:00+00:00",
    "fin_candidature": "2026-06-01T00:00:00+00:00",
    "debut_vacance_poste": "2026-09-01T00:00:00+00:00",
    "date_archivage": None,
    "conditions": {
        "salaire_titulaire": "Selon grille indiciaire",
        "salaire_contractuel": "Entre 3 000 et 3 500 € bruts mensuels",
    },
}

LIST_OFFERS_EXAMPLES = [
    OpenApiExample(
        "Success - active offers",
        summary="Liste des offres d'emploi actives",
        description=(
            "Les offres d'emploi sans date d'archivage sont retournées paginées"
        ),
        value=_LIST_OFFERS_EXAMPLE_OFFER,
        response_only=True,
        status_codes=["200"],
    ),
    OpenApiExample(
        "Success - archived offers",
        summary="Liste des offres d'emploi archivées",
        description=(
            "Les offres d'emploi avec une date d'archivage sont retournées paginées"
        ),
        value=_LIST_OFFERS_EXAMPLE_OFFER
        | {"date_archivage": "2026-05-17T12:42:42.873000+00:00"},
        response_only=True,
        status_codes=["200"],
    ),
    OpenApiExample(
        "Success - X-Fields",
        summary="Champs choisis avec X-Fields",
        description=(
            "Réponse à `X-Fields: reference,titre,localisation{departement},"
            "criteres{experience}`"
        ),
        value={
            "reference": "2026-999999",
            "titre": "Responsable de la Division des Affaires Financières H/F",
            "localisation": [{"departement": "91"}],
            "criteres": {"experience": "CONFIRME"},
        },
        response_only=True,
        status_codes=["200"],
    ),
    _EXAMPLE_SERVER_ERROR,
]

LIST_METIERS_DESCRIPTION = """
Retourne la liste paginée des métiers, triée par `code_emploi_csp`
puis par identifiant : l'ordre ne change pas d'un appel à l'autre. Les métiers
peuvent être filtrés selon leur domaine fonctionnel (`domaine`), leur code
(`code_emploi_csp`), leur statut (`actif`) et leur versant (`versant`). Sans
filtre, tous les métiers sont renvoyés, actifs ou archivés.

Le champ `code_emploi_csp` d'un métier est la valeur à renseigner dans
`profession.metier` de
[`POST /api/v1/offres/creer_modifier`][creer_modifier],
et `referentiel` celle de `profession.referentiel`. Ce code vient du RMFP
(« Code CSP ») : plusieurs métiers peuvent partager le même code.

[creer_modifier]: #tag/offres/operation/v1_offres_creer_modifier_create
"""

LIST_METIERS_EXAMPLES = [
    OpenApiExample(
        "Success - all",
        summary="Liste de tous les métiers",
        description=("Les métiers sont retournés paginés"),
        value={
            "libelle": "Cheffe / Chef de projet politique de la ville",
            "description": (
                "Mettre en oeuvre les orientations stratégiques en matière"
                "de développement social et de redynamisation des espaces "
                "urbains des Quartiers Politique de la Ville"
            ),
            "domaine_fonctionnel_code": "AMT",
            "versants": ["FPT"],
            "activites": [
                (
                    "Animer et participer aux instances techniques et"
                    "de pilotage de la politique de la ville"
                ),
                (
                    "Instruire les programmations d'actions :"
                    "suivi administratif, financier et opérationnel"
                ),
                (
                    "Assurer un rôle de conseil et d'information auprès"
                    "des différents interlocuteurs"
                ),
            ],
            "conditions_particulieres": [],
            "code_emploi_csp": "ERAMT001",
            "libelle_emploi_csp": "Cheffe / Chef de projet politique de la ville",
            "actif": True,
            "referentiel": "RMFPv2",
        },
        response_only=True,
        status_codes=["200"],
    ),
    OpenApiExample(
        "Success - filtered",
        summary="Liste des métiers filtrés",
        description=(
            "Les métiers correspondant à tous les filtres sont retournés paginés "
            "(ex. `?domaine=AGR,ENV&versant=FPE&actif=true`)"
        ),
        value={
            "libelle": "Personne ressource en santé et protection animales",
            "description": (
                "Mobilise sa compétence dans la gestion et le suivi de la "
                "santé et de la protection animale en appui aux services "
                "territoriaux de l'État"
            ),
            "domaine_fonctionnel_code": "AGR",
            "versants": ["FPE"],
            "activites": [
                (
                    "Mettre en oeuvre la compétence technique et "
                    "scientifique dans son domaine de compétence par un "
                    "appui ponctuel à un service départemental confronté "
                    "à une situation particulière"
                ),
                (
                    "Apporter un appui dans l'élaboration des normes,"
                    "des instructions et des méthodes d'inspection"
                ),
            ],
            "conditions_particulieres": ["Déplacements nationaux et internationaux"],
            "code_emploi_csp": "ERAGR001",
            "libelle_emploi_csp": (
                "Chargée / Chargé de la sécurité sanitaire de l'alimentation, "
                "de la santé des végétaux et du bien-être animal"
            ),
            "actif": True,
            "referentiel": "RMFPv2",
        },
        response_only=True,
        status_codes=["200"],
    ),
    OpenApiExample(
        "Error - malformed payload",
        summary="Données invalides",
        description=("Les données passées dans le payload sont incorrectes"),
        value={"error": "string"},
        response_only=True,
        status_codes=["400"],
    ),
    _EXAMPLE_SERVER_ERROR,
]

LIST_ORGANISMES_DESCRIPTION = """
Retourne la liste paginée des organismes du référentiel CSPLab (FINESS,
GIPCDG et DILA). Les organismes supprimés ne sont pas renvoyés. La liste est triée
par `nom`, puis par `id`.

Filtres disponibles :

- `versant` — une ou plusieurs valeurs séparées par une virgule (ex. `FPE,FPT`).
- `siret` — SIRET exact, sur 14 caractères.
- `nom` — recherche partielle sur le nom, insensible à la casse et aux accents.
- `departement` — code du département de l'organisme (ex. `75`, `2A`, `971`).
- `referentiel` — référentiel source : `FINESS`, `GIPCDG` ou `DILA`.

Les champs `nom` et `siret` d'un organisme sont les valeurs à reprendre dans le bloc
`organisation` de
[`POST /api/v1/offres/creer_modifier`][creer_modifier].

Une page au-delà de la dernière renvoie une erreur `404`.

### Consulter le référentiel sans l'API

Sur l'environnement de démonstration uniquement, l'interface
[Fret](https://demo.csplab.incubateur.net/fret/organismes) permet de filtrer les
organismes, de voir leurs rattachements, de les exporter en tableur et de signaler
un écart.

[creer_modifier]: #tag/offres/operation/v1_offres_creer_modifier_create
"""

LIST_ORGANISMES_EXAMPLES = [
    OpenApiExample(
        "Success",
        summary="Liste des organismes",
        description="Les organismes sont retournés paginés.",
        value={
            "id": "3f1c2a4e-8b7d-4c9a-9e2f-1a2b3c4d5e6f",
            "nom": "Centre hospitalier de Bastia",
            "versant": "FPH",
            "siret": "26200017900016",
            "parent_id": None,
            "referentiel": "FINESS",
            "external_id": "2B0000020",
            "millesime": "2026-10",
            "localisation": {
                "zone_geographique": "EU",
                "pays": "FRA",
                "region": "94",
                "departement": "2B",
            },
        },
        response_only=True,
        status_codes=["200"],
    ),
    OpenApiExample(
        "Error - invalid filter",
        summary="Filtre invalide",
        description="Un des filtres passés en paramètre est incorrect.",
        value={
            "error": "versant : Valeurs de versant invalides : FPX. "
            "Valeurs autorisées : FPE, FPH, FPT."
        },
        response_only=True,
        status_codes=["400"],
    ),
    _EXAMPLE_SERVER_ERROR,
]

UPSERT_OFFERS_DESCRIPTION = """
Crée ou met à jour entre 1 et 100 offres d'emploi à la fois, via un payload JSON.

- Les offres sont identifiées par leur `identification.reference` et le `source_id` \
de l'appel.
- Une offre existante est mise à jour, une offre inconnue est créée.
- Une mise à jour remplace toute l'offre : un champ facultatif omis ou à `null` est \
effacé (sauf `profession.domaine`, déduit du métier, et `profession.referentiel`, \
`nombre_postes` et `gestion_ats`, qui reprennent leur valeur par défaut), et les \
lieux envoyés remplacent les lieux enregistrés. Envoyez l'offre complète à chaque \
mise à jour.
- Une offre archivée renvoyée est réactivée.
- Un champ facultatif sans valeur s'omet ou vaut `null`.

### Référence générée automatiquement

Si vous n'avez pas de référence pour une offre, envoyez `"auto"` dans \
`identification.reference`. CSPLab génère alors une référence au format \
`CSP-AAAA-NNNNNN` (année, puis numéro séquentiel), par exemple \
`CSP-2026-000042`. La séquence est commune à toutes les sources et repart de 1 \
chaque année.

La réponse liste dans `offres` chaque offre créée ou mise à jour, avec son `index` \
dans le payload, sa `reference` finale et son `statut` (`creee` ou `mise_a_jour`). \
L'`index` permet de retrouver la référence générée pour chaque offre envoyée en \
`"auto"`.

Chaque offre rejetée apparaît dans `errors` avec son `index` dans le payload.

Une référence ne peut figurer qu'une fois dans le payload : si plusieurs offres \
portent la même référence, elles sont toutes rejetées dans `errors`, même celles qui \
sont valides, et \
les autres offres sont traitées. `"auto"` n'est pas concerné.

**Important :** `"auto"` crée toujours une nouvelle offre. Pour mettre à jour \
l'offre ensuite, conservez la référence renvoyée et envoyez-la à la place de \
`"auto"`. Sinon, chaque envoi crée un doublon.

Le format `CSP-AAAA-NNNNNN` est réservé aux références générées par CSPLab. Une \
référence à ce format n'est acceptée que pour mettre à jour une offre existante \
de la source. Sinon, l'offre est rejetée dans `errors`.

### Organisme de l'offre

Le bloc `organisation` attend le `nom` et le `siret` de l'organisme. Ces valeurs se \
retrouvent avec [`GET /api/v1/organismes`][organismes] (filtres `nom` et `siret`).

### Consulter les offres transmises

Sur l'environnement de démonstration uniquement, les offres transmises peuvent être \
consultées dans l'interface [Fret](https://demo.csplab.incubateur.net/fret/offres).

[organismes]: #tag/organismes/operation/v1_organismes_list
"""

UPSERT_OFFERS_EXAMPLES = [
    OpenApiExample(
        "Success",
        summary="Offres créées ou mises à jour",
        description=(
            "Trois offres envoyées : la première avec une référence existante, la "
            'deuxième rejetée, la troisième avec `"auto"`. La référence générée '
            "pour la troisième se retrouve grâce à son `index` (2)."
        ),
        value={
            "creees": 1,
            "mises_a_jour": 1,
            "offres": [
                {"index": 0, "reference": "REF-001", "statut": "mise_a_jour"},
                {"index": 2, "reference": "CSP-2026-000042", "statut": "creee"},
            ],
            "errors": [
                {
                    "index": 1,
                    "offre": {"reference": "auto", "versant": "FPE"},
                    "error": {"titre": ["Ce champ ne peut être nul."]},
                }
            ],
        },
        response_only=True,
        status_codes=["201"],
    ),
]
