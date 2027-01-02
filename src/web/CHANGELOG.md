# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.10.0] - 2027-01-02

### Cms

#### <!-- 1 --> Added

- Crée le socle de l'outil éditorial ([#3202](https://github.com/betagouv/csplab/pull/3202))
- Ajoute le modèle « actualité » ([#3215](https://github.com/betagouv/csplab/pull/3215))
- Ajoute l'aperçu d'une actualité ([#3230](https://github.com/betagouv/csplab/pull/3230))


### Design-system

#### <!-- 2 --> Modified

- Dispose les exemples des stories avec deux composants partagés ([#3044](https://github.com/betagouv/csplab/pull/3044))
- Retire les styles écrits dans les stories ([#3051](https://github.com/betagouv/csplab/pull/3051))
- Remplace tailwind css par un reset css explicite ([#3030](https://github.com/betagouv/csplab/pull/3030))

#### <!-- 3 --> Fixed

- Rend les notifications utilisables quand un tiroir est ouvert ([#3109](https://github.com/betagouv/csplab/pull/3109))
- Rend les contrôles visibles en contraste élevé ([#3171](https://github.com/betagouv/csplab/pull/3171))
- Corrige les anneaux de focus coupés dans l'ATS ([#3172](https://github.com/betagouv/csplab/pull/3172))
- Corrige le défilement de la barre d'onglets ([#3173](https://github.com/betagouv/csplab/pull/3173))

#### <!-- 4 --> Documentation

- Relit les décisions d'interface, nommées UIDR ([#2955](https://github.com/betagouv/csplab/pull/2955))


### Ingestion

#### <!-- 0 --> Breaking Changes

- Ajoute la création de poste et des valeurs explicites à vacance_poste ([#3137](https://github.com/betagouv/csplab/pull/3137))
- Limite les offres de l'API à une catégorie, sauf sources autorisées ([#3136](https://github.com/betagouv/csplab/pull/3136))

#### <!-- 1 --> Added

- Accepte la langue des signes française avec le code FSL dans l'API ([#3098](https://github.com/betagouv/csplab/pull/3098))
- Ajoute le nombre de postes aux offres de l'API ([#3135](https://github.com/betagouv/csplab/pull/3135))
- Envoie les nouvelles valeurs de vacance_poste pour les offres Talentsoft ([#3138](https://github.com/betagouv/csplab/pull/3138))
- Ajoute les dépréciations à venir à la documentation et au changelog de l'API ([#3140](https://github.com/betagouv/csplab/pull/3140))
- Liste les organismes publics dans l'ordre de leur hiérarchie ([#3153](https://github.com/betagouv/csplab/pull/3153))
- Ajoute une page Fret pour consulter le référentiel des organismes ([#3154](https://github.com/betagouv/csplab/pull/3154))
- Exporte le référentiel des organismes en tableur depuis Fret ([#3155](https://github.com/betagouv/csplab/pull/3155))
- Distingue les offres et les organismes dans l'interface Fret ([#3156](https://github.com/betagouv/csplab/pull/3156))
- Trace l'archivage et la réactivation des offres par l'API ([#3169](https://github.com/betagouv/csplab/pull/3169))

#### <!-- 3 --> Fixed

- Compare la clé d'API avec hmac.compare_digest ([#3092](https://github.com/betagouv/csplab/pull/3092))
- Vérifie le certificat de PostgreSQL sur Scalingo ([#3033](https://github.com/betagouv/csplab/pull/3033))
- Rejette les offres dont la référence figure plusieurs fois dans un envoi ([#3036](https://github.com/betagouv/csplab/pull/3036))
- Journalise la trace des erreurs 500 de l'API offres ([#3149](https://github.com/betagouv/csplab/pull/3149))
- Corrige les SIRET de l'AEFE et de l'Institut de physique du CNRS ([#3141](https://github.com/betagouv/csplab/pull/3141))

#### <!-- 4 --> Documentation

- Uniformise la référence Redoc et présente le flux d'authentification ([#3042](https://github.com/betagouv/csplab/pull/3042))
- Décrit TEMPS_PARTIEL comme un temps non complet dans l'API ([#3099](https://github.com/betagouv/csplab/pull/3099))
- Présente l'interface Fret des organismes dans la documentation de l'API ([#3157](https://github.com/betagouv/csplab/pull/3157))


### Notifications

#### <!-- 1 --> Added

- Configure l'envoi des courriels par Scaleway TEM ([#2985](https://github.com/betagouv/csplab/pull/2985))
- Enregistre les courriels envoyés et leurs statuts ([#2986](https://github.com/betagouv/csplab/pull/2986))
- Envoie les courriels en tâche de fond avec Huey ([#2987](https://github.com/betagouv/csplab/pull/2987))
- Vérifie la signature des messages Scaleway Topics and Events ([#2988](https://github.com/betagouv/csplab/pull/2988))
- Suit les statuts des courriels grâce aux webhooks Scaleway TEM ([#2989](https://github.com/betagouv/csplab/pull/2989))
- Rattrape les statuts manquants des courriels auprès de Scaleway ([#2990](https://github.com/betagouv/csplab/pull/2990))
- N'envoie plus de courriel aux adresses bloquées ([#2991](https://github.com/betagouv/csplab/pull/2991))
- Supprime les traces d'envoi de courriels après 12 mois ([#2992](https://github.com/betagouv/csplab/pull/2992))
- Signale les problèmes d'envoi de courriels dans la route de santé ([#2993](https://github.com/betagouv/csplab/pull/2993))

#### <!-- 3 --> Fixed

- Valide l'URL d'abonnement SNS par motif ([#3177](https://github.com/betagouv/csplab/pull/3177))


### Ocr

#### <!-- 3 --> Fixed

- Compare la clé d'API à temps constant ([#3133](https://github.com/betagouv/csplab/pull/3133))


### Recruteur

#### <!-- 1 --> Added

- Journalise la visibilité des notes dans l'historique ([#3084](https://github.com/betagouv/csplab/pull/3084))
- L'historique suit la visibilité des notes ([#3108](https://github.com/betagouv/csplab/pull/3108))
- Trace le motif de refus dans l'historique ([#3112](https://github.com/betagouv/csplab/pull/3112))
- Refuse de modifier ou révoquer son propre rôle ([#2966](https://github.com/betagouv/csplab/pull/2966))
- Ajoute une phrase par activité dans l'historique d'une candidature ([#3021](https://github.com/betagouv/csplab/pull/3021))
- Historique du recrutement ([#3022](https://github.com/betagouv/csplab/pull/3022))
- Ajoute l'historique d'activité aux paramètres de l'organisme ([#3024](https://github.com/betagouv/csplab/pull/3024))
- Précise l'historique de l'organisme ([#3142](https://github.com/betagouv/csplab/pull/3142))
- Ajoute des liens vers les pages citées dans l'historique d'activité ([#3032](https://github.com/betagouv/csplab/pull/3032))
- Retire de l'historique les lignes superflues ([#3144](https://github.com/betagouv/csplab/pull/3144))
- Donne à l'historique l'accès aux notes et messages ([#3146](https://github.com/betagouv/csplab/pull/3146))
- Filtre les historiques d'activité par type d'évènement ([#3045](https://github.com/betagouv/csplab/pull/3045))
- Affiche le motif de refus dans l'historique d'activité ([#3134](https://github.com/betagouv/csplab/pull/3134))
- Ajoute un lien vers la candidature dont l'étape vient de changer ([#3110](https://github.com/betagouv/csplab/pull/3110))
- Prévient si le membre révoqué est seul responsable ([#3150](https://github.com/betagouv/csplab/pull/3150))
- Expose l'historique d'activité d'une offre ([#3162](https://github.com/betagouv/csplab/pull/3162))
- Ajoute les droits des agents sur les offres ([#3160](https://github.com/betagouv/csplab/pull/3160))
- Ajoute un statut aux offres ([#3165](https://github.com/betagouv/csplab/pull/3165))
- Expose le détail d'une offre ([#3176](https://github.com/betagouv/csplab/pull/3176))
- Garde la page de l'historique d'activité dans l'adresse ([#3161](https://github.com/betagouv/csplab/pull/3161))
- Ajoute le endpoint de liste des offres pour un organisme ([#3195](https://github.com/betagouv/csplab/pull/3195))
- Expose les actions autorisées dans la liste des offres ([#3206](https://github.com/betagouv/csplab/pull/3206))
- Expose les actions autorisées dans le détail d'offre ([#3212](https://github.com/betagouv/csplab/pull/3212))
- Encadre et trace les changements de statut d'une offre ([#3166](https://github.com/betagouv/csplab/pull/3166))

#### <!-- 2 --> Modified

- Évite la relecture du rôle de recrutement ([#2874](https://github.com/betagouv/csplab/pull/2874))

#### <!-- 3 --> Fixed

- Met à jour l'historique d'une candidature après chaque action ([#3102](https://github.com/betagouv/csplab/pull/3102))
- Refuse les seeds recruteur en production ([#2925](https://github.com/betagouv/csplab/pull/2925))
- Signale sous le champ un nom d'étape déjà utilisé ([#3151](https://github.com/betagouv/csplab/pull/3151))
- Aligne les types d'étiquette du formulaire sur la page ([#3152](https://github.com/betagouv/csplab/pull/3152))
- Retire des équipes les membres déjà révoqués ([#3159](https://github.com/betagouv/csplab/pull/3159))
- Protège les données hors seed lors d'un reseed forcé ([#3217](https://github.com/betagouv/csplab/pull/3217))


### Referentiel

#### <!-- 1 --> Added

- Ajoute le contrat d'échange des actualités ([#3199](https://github.com/betagouv/csplab/pull/3199))


### Tooling

#### <!-- 1 --> Added

- Ajoute une politique de sécurité et complète le security.txt ([#3107](https://github.com/betagouv/csplab/pull/3107))
- Signale un token Scalingo révoqué dans la sauvegarde des bases ([#3093](https://github.com/betagouv/csplab/pull/3093))

#### <!-- 2 --> Modified

- Met en cache long les fichiers compilés par vite ([#3163](https://github.com/betagouv/csplab/pull/3163))

#### <!-- 3 --> Fixed

- Revoit le contenu des erreurs remontées par le back ([#2971](https://github.com/betagouv/csplab/pull/2971))
- Resserre les options d'initialisation de Sentry ([#2915](https://github.com/betagouv/csplab/pull/2915))
- Répond 500 à toute erreur inattendue de l'API ([#3174](https://github.com/betagouv/csplab/pull/3174))

#### <!-- 4 --> Documentation

- Ajoute l'index AGENTS.md et le relais CLAUDE.md ([#2954](https://github.com/betagouv/csplab/pull/2954))
- Propose l'ADR de l'outil éditorial indépendant ([#3196](https://github.com/betagouv/csplab/pull/3196))


## [0.9.0] - 2026-12-21

### Design-system

#### <!-- 1 --> Added

- Ajoute une règle ESLint contre les tailles, graisses et rayons en dur ([#2761](https://github.com/betagouv/csplab/pull/2761))

#### <!-- 2 --> Modified

- Range le style de la liste de CspSelect dans un bloc sans scoped ([#2928](https://github.com/betagouv/csplab/pull/2928))

#### <!-- 3 --> Fixed

- Déclare color-scheme et montre l'onglet actif ([#2777](https://github.com/betagouv/csplab/pull/2777))
- Dessine la barre d'erreur des champs dans la marge ([#2924](https://github.com/betagouv/csplab/pull/2924))


### Ingestion

#### <!-- 1 --> Added

- Ajoute une route de santé vérifiant base, Redis et workers Celery ([#2852](https://github.com/betagouv/csplab/pull/2852))
- Ajoute les documents facultatifs aux critères d'une offre ([#2891](https://github.com/betagouv/csplab/pull/2891))
- Vérifie l'espace disque libre dans la route de santé ([#2946](https://github.com/betagouv/csplab/pull/2946))
- Accepte le code pays XKX pour le Kosovo ([#3009](https://github.com/betagouv/csplab/pull/3009))
- Champs facultatifs omis ou null dans creer_modifier ([#2901](https://github.com/betagouv/csplab/pull/2901))

#### <!-- 2 --> Modified

- Utilise le service list_sources dans la vue SourcesListView ([#2873](https://github.com/betagouv/csplab/pull/2873))
- Renomme le service liste_offres en list_offers ([#2875](https://github.com/betagouv/csplab/pull/2875))
- Sert la liste des offres fake-ts depuis un service ([#2876](https://github.com/betagouv/csplab/pull/2876))
- Supprime le usecase ListOffersUsecase et le filtrage par repository ([#2877](https://github.com/betagouv/csplab/pull/2877))

#### <!-- 3 --> Fixed

- N'expose plus Flower publiquement, accès par tunnel SSH Scalingo ([#2845](https://github.com/betagouv/csplab/pull/2845))
- Borne le chemin et la méthode du journal des appels ([#2782](https://github.com/betagouv/csplab/pull/2782))
- Exige un broker Redis en TLS vérifié sur Scalingo ([#3031](https://github.com/betagouv/csplab/pull/3031))

#### <!-- 4 --> Documentation

- Signale dans Redoc les routes réservées à CSPLab ([#3013](https://github.com/betagouv/csplab/pull/3013))
- Précise les offres par source et les métiers archivés dans le guide ([#3015](https://github.com/betagouv/csplab/pull/3015))


### Ocr

#### <!-- 1 --> Added

- Renvoie le commit déployé dans la route de santé ([#3041](https://github.com/betagouv/csplab/pull/3041))


### Recruteur

#### <!-- 0 --> Breaking Changes

- Recherche d'agent en liste, refus de lecture en 404 ([#2839](https://github.com/betagouv/csplab/pull/2839))
- Applique le format d'erreur de l'ATS aux organismes ([#2743](https://github.com/betagouv/csplab/pull/2743))
- Distingue les superviseurs invités des organismes ([#2934](https://github.com/betagouv/csplab/pull/2934))
- Distingue les responsables invités des recrutements ([#2936](https://github.com/betagouv/csplab/pull/2936))
- Type les détails de l'historique par un TypedDict ([#2999](https://github.com/betagouv/csplab/pull/2999))

#### <!-- 1 --> Added

- Retire rôles et étiquettes d'équipe à la révocation ([#2819](https://github.com/betagouv/csplab/pull/2819))
- Affiche le vrai journal d'une candidature ([#2844](https://github.com/betagouv/csplab/pull/2844))
- Lit le code des erreurs de l'ATS ([#2790](https://github.com/betagouv/csplab/pull/2790))
- Précise les erreurs de création d'organisme et d'ajout d'utilisateur ([#2805](https://github.com/betagouv/csplab/pull/2805))
- Affiche le téléphone et la ville du candidat ([#2825](https://github.com/betagouv/csplab/pull/2825))
- Garde l'ancienne valeur dans le journal d'audit ([#2886](https://github.com/betagouv/csplab/pull/2886))
- Expose l'historique d'activité d'un recrutement ([#2899](https://github.com/betagouv/csplab/pull/2899))
- Expose l'historique d'activité d'un organisme ([#2902](https://github.com/betagouv/csplab/pull/2902))
- Ajoute aux logs d'audit les détails de l'historique ([#2932](https://github.com/betagouv/csplab/pull/2932))
- Expose le nom du membre dans l'historique d'activité ([#3003](https://github.com/betagouv/csplab/pull/3003))
- Filtre l'historique d'activité par type d'évènement ([#2941](https://github.com/betagouv/csplab/pull/2941))
- Expose le type d'acteur, le fichier et l'objet du fil ([#3050](https://github.com/betagouv/csplab/pull/3050))

#### <!-- 3 --> Fixed

- Garde la recherche après un échec de rechargement ([#2871](https://github.com/betagouv/csplab/pull/2871))
- Date la liaison agent-organisme à chaque modification ([#2892](https://github.com/betagouv/csplab/pull/2892))
- Ne garde plus les notes d'une candidature dans le cache du navigateur ([#2957](https://github.com/betagouv/csplab/pull/2957))


### Tooling

#### <!-- 1 --> Added

- Ajoute une route de santé web vérifiant base, Redis, S3 et worker ([#2851](https://github.com/betagouv/csplab/pull/2851))
- Signale la fin des jobs cron à n8n ([#2853](https://github.com/betagouv/csplab/pull/2853))
- Synchronise la surveillance des crons n8n avec cron.json ([#2913](https://github.com/betagouv/csplab/pull/2913))
- Renvoie le commit déployé dans les routes de santé ([#2908](https://github.com/betagouv/csplab/pull/2908))
- Vérifie l'espace disque libre dans la route de santé web ([#2945](https://github.com/betagouv/csplab/pull/2945))

#### <!-- 2 --> Modified

- Charge qdrant et polars seulement quand ils servent ([#2963](https://github.com/betagouv/csplab/pull/2963))

#### <!-- 3 --> Fixed

- Corrige les tâches portless en reprenant celles de mise.toml ([#2809](https://github.com/betagouv/csplab/pull/2809))
- N'exporte pas les secrets OCR en démo, faute d'app OCR ([#2850](https://github.com/betagouv/csplab/pull/2850))
- Logs du CV sans message d'erreur, filtre Sentry étendu ([#2792](https://github.com/betagouv/csplab/pull/2792))
- Corrige la vérification du schéma et des types non indexés ([#2919](https://github.com/betagouv/csplab/pull/2919))
- Vérifie le certificat de PostgreSQL du Service Web sur Scalingo ([#3034](https://github.com/betagouv/csplab/pull/3034))

#### <!-- 4 --> Documentation

- Range les documents de docs/ dans un dossier par nature ([#2862](https://github.com/betagouv/csplab/pull/2862))
- Écrit l'en-tête des décisions au format de l'ADR-014 ([#2865](https://github.com/betagouv/csplab/pull/2865))
- Passe les ADR des tests et des vues du front à l'ADR-014 ([#2866](https://github.com/betagouv/csplab/pull/2866))
- Passe la langue des identifiants en convention ([#2867](https://github.com/betagouv/csplab/pull/2867))
- Propose l'ADR de la livraison commune du front et de l'API de l'ATS ([#2868](https://github.com/betagouv/csplab/pull/2868))
- Ajoute un guide de contribution ([#2887](https://github.com/betagouv/csplab/pull/2887))
- Ajoute un guide par outil du dépôt ([#2893](https://github.com/betagouv/csplab/pull/2893))
- Traduit et allège les guides du front ([#2894](https://github.com/betagouv/csplab/pull/2894))
- Réécrit le guide des secrets et sépare leur copie ([#2895](https://github.com/betagouv/csplab/pull/2895))
- Traduit et allège le guide des tests d'accessibilité ([#2896](https://github.com/betagouv/csplab/pull/2896))
- Réduit le README à une présentation ([#2897](https://github.com/betagouv/csplab/pull/2897))
- Réorganise les conventions du front en organisation, code et tests ([#2904](https://github.com/betagouv/csplab/pull/2904))
- Présente l'ingestion et l'OCR comme les autres services ([#2958](https://github.com/betagouv/csplab/pull/2958))


## [0.8.0] - 2026-12-07

### Candidatures

#### <!-- 2 --> Modified

- Retire la soumission de candidature inutilisée ([#2771](https://github.com/betagouv/csplab/pull/2771))


### Design-system

#### <!-- 2 --> Modified

- Retire au kit ses imports de l'API et des stores ([#2757](https://github.com/betagouv/csplab/pull/2757))
- Ajoute un composant commun pour la zone de messages des champs ([#2759](https://github.com/betagouv/csplab/pull/2759))

#### <!-- 3 --> Fixed

- Nomme les cartes d'après leur titre ([#2592](https://github.com/betagouv/csplab/pull/2592))
- Nomme le bouton du compte d'après son texte visible ([#2667](https://github.com/betagouv/csplab/pull/2667))
- Place le bandeau d'information au début du contenu principal ([#2715](https://github.com/betagouv/csplab/pull/2715))
- Corrige les en-têtes vides, l'ordre des titres et les repères de l'ATS ([#2720](https://github.com/betagouv/csplab/pull/2720))
- Lit la présence des slots dans le gabarit ([#2810](https://github.com/betagouv/csplab/pull/2810))


### Identite

#### <!-- 2 --> Modified

- Renomme OrganismeAction en PermissionAction ([#2581](https://github.com/betagouv/csplab/pull/2581))
- Renomme PermissionService et sa méthode authorize ([#2590](https://github.com/betagouv/csplab/pull/2590))
- Retire la chaîne de création de l'agent morte ([#2722](https://github.com/betagouv/csplab/pull/2722))
- Retire le container DI et un mapper sans appelant ([#2823](https://github.com/betagouv/csplab/pull/2823))

#### <!-- 3 --> Fixed

- Décompte par adresse IP les appels anonymes du throttle user ([#2678](https://github.com/betagouv/csplab/pull/2678))

#### <!-- 4 --> Documentation

- Documente en français les routes de jeton dans Redoc ([#2679](https://github.com/betagouv/csplab/pull/2679))


### Ingestion

#### <!-- 0 --> Breaking Changes

- Borne et normalise criteres et conditions dans l'API offres ([#2580](https://github.com/betagouv/csplab/pull/2580))
- Rattache l'offre à l'organisme de son SIRET dans l'API offres ([#2586](https://github.com/betagouv/csplab/pull/2586))
- Attribue l'identifiant des organismes créés par lot côté serveur ([#2641](https://github.com/betagouv/csplab/pull/2641))

#### <!-- 1 --> Added

- Habille la documentation Redoc de l'API aux couleurs du DSFR ([#2610](https://github.com/betagouv/csplab/pull/2610))
- Ajoute un script interactif pour créer et supprimer les webhooks Talentsoft ([#2509](https://github.com/betagouv/csplab/pull/2509))
- Ajoute le lien entre une offre et un organisme ([#2585](https://github.com/betagouv/csplab/pull/2585))
- Ajoute la profession, le SIRET et les dates aux offres d'une source ([#2707](https://github.com/betagouv/csplab/pull/2707))
- Enrichit la liste des offres de l'API v1 ([#2710](https://github.com/betagouv/csplab/pull/2710))
- Choisit les champs de la liste des offres avec X-Fields ([#2708](https://github.com/betagouv/csplab/pull/2708))
- Importe les emplois de référence RMFP_EMPL_REF_CSP depuis INGRES ([#2767](https://github.com/betagouv/csplab/pull/2767))
- Renvoie le libellé de l'emploi de référence dans la liste des métiers ([#2768](https://github.com/betagouv/csplab/pull/2768))
- Ajoute un bloc de navigation commun aux pages de documentation de l'API ([#2843](https://github.com/betagouv/csplab/pull/2843))

#### <!-- 2 --> Modified

- Ajoute le service d'enregistrement des offres ([#2582](https://github.com/betagouv/csplab/pull/2582))
- Enregistre les offres de l'API via le service ([#2583](https://github.com/betagouv/csplab/pull/2583))
- Retire le use case d'enregistrement des offres ([#2584](https://github.com/betagouv/csplab/pull/2584))
- Lit la liste des offres de l'API v1 via un QuerySet ([#2705](https://github.com/betagouv/csplab/pull/2705))
- Lit les offres d'une source de l'API v1 via un QuerySet ([#2706](https://github.com/betagouv/csplab/pull/2706))

#### <!-- 3 --> Fixed

- Garde l'URL des routes lisible au survol dans la documentation de l'API ([#2645](https://github.com/betagouv/csplab/pull/2645))
- Réserve l'import de concours à la clé d'API ([#2688](https://github.com/betagouv/csplab/pull/2688))
- Documente les 401 selon l'authentification et traduit les refus ([#2694](https://github.com/betagouv/csplab/pull/2694))
- Désigne le parent d'un organisme par son external_id ([#2642](https://github.com/betagouv/csplab/pull/2642))
- Ne renvoie plus le message brut d'une exception dans les offres rejetées ([#2748](https://github.com/betagouv/csplab/pull/2748))
- Journalise l'erreur 500 de l'upsert des organismes ([#2739](https://github.com/betagouv/csplab/pull/2739))
- Purge au démarrage de Huey les verrous de nettoyage ([#2713](https://github.com/betagouv/csplab/pull/2713))
- Rejette une offre trop longue au lieu du lot entier ([#2745](https://github.com/betagouv/csplab/pull/2745))
- Renvoie le libellé de l'emploi de référence dans metier_libelle ([#2769](https://github.com/betagouv/csplab/pull/2769))

#### <!-- 4 --> Documentation

- Met à jour le guide de l'API et le rend plus lisible avec le DSFR ([#2627](https://github.com/betagouv/csplab/pull/2627))
- Documente les limites d'appels de chaque route dans Redoc ([#2611](https://github.com/betagouv/csplab/pull/2611))
- Corrige l'adresse de l'interface Fret de démo dans la documentation de l'API ([#2821](https://github.com/betagouv/csplab/pull/2821))
- Documente la compression gzip des réponses de l'API ([#2813](https://github.com/betagouv/csplab/pull/2813))


### Recruteur

#### <!-- 0 --> Breaking Changes

- Uniformise le 404 des candidatures inaccessibles ([#2704](https://github.com/betagouv/csplab/pull/2704))

#### <!-- 1 --> Added

- Expose les actions autorisées des étapes d'organisme ([#2527](https://github.com/betagouv/csplab/pull/2527))
- Ajoute les actions autorisées aux étapes de recrutement ([#2538](https://github.com/betagouv/csplab/pull/2538))
- Indique si un motif de refus est requis par étape ([#2568](https://github.com/betagouv/csplab/pull/2568))
- Modifie le motif de refus d'une candidature ([#2655](https://github.com/betagouv/csplab/pull/2655))
- Intègre l'étiquette d'un membre de l'équipe de recrutement ([#2637](https://github.com/betagouv/csplab/pull/2637))
- Personnalise les étapes selon leurs actions autorisées ([#2625](https://github.com/betagouv/csplab/pull/2625))
- Interdit de modifier un autre Responsable ([#2675](https://github.com/betagouv/csplab/pull/2675))
- Retire le motif disponibilité ([#2698](https://github.com/betagouv/csplab/pull/2698))
- Expose le téléphone et la ville du candidat ([#2662](https://github.com/betagouv/csplab/pull/2662))
- Edition motif refus ([#2723](https://github.com/betagouv/csplab/pull/2723))
- Ajoute un gestionnaire d'erreurs commun à l'ATS ([#2733](https://github.com/betagouv/csplab/pull/2733))
- Suit les droits de chaque membre ([#2724](https://github.com/betagouv/csplab/pull/2724))
- Trie les recrutements sur le total de candidatures ([#2669](https://github.com/betagouv/csplab/pull/2669))
- Expose type, related_type et name des activités ([#2783](https://github.com/betagouv/csplab/pull/2783))
- Journalise documents et message d'une conversation ([#2785](https://github.com/betagouv/csplab/pull/2785))
- Journalise les retraits d'une étiquette supprimée ([#2786](https://github.com/betagouv/csplab/pull/2786))

#### <!-- 2 --> Modified

- Réserve View aux écrans et Section aux blocs ([#2525](https://github.com/betagouv/csplab/pull/2525))
- Découpe les recrutements en un écran par onglet ([#2528](https://github.com/betagouv/csplab/pull/2528))
- Renomme not_supprimes en actives (organismes) ([#2654](https://github.com/betagouv/csplab/pull/2654))
- Ouvre la modale de refus selon motif_refus_required ([#2624](https://github.com/betagouv/csplab/pull/2624))
- Uniformise l'affichage du nom des personnes ([#2702](https://github.com/betagouv/csplab/pull/2702))
- Remonte le rôle du demandeur dans les listes ([#2690](https://github.com/betagouv/csplab/pull/2690))
- Découpe le panneau en un écran par onglet ([#2619](https://github.com/betagouv/csplab/pull/2619))
- Imbrique les sous-routes de notes et messages ([#2622](https://github.com/betagouv/csplab/pull/2622))
- Réunit les formulaires d'ajout d'un agent à un organisme ou à une équipe ([#2760](https://github.com/betagouv/csplab/pull/2760))
- Prépare le schéma du journal d'audit ([#2775](https://github.com/betagouv/csplab/pull/2775))
- Journal d'audit des étapes et des agents ([#2778](https://github.com/betagouv/csplab/pull/2778))
- Journal d'audit des notes, messages et comptes ([#2779](https://github.com/betagouv/csplab/pull/2779))
- Rattache les anciennes lignes du journal d'audit ([#2780](https://github.com/betagouv/csplab/pull/2780))

#### <!-- 3 --> Fixed

- Uniformise le 404 des endpoints de candidature ([#2636](https://github.com/betagouv/csplab/pull/2636))
- Met à jour la liste du kanban après un changement d'étape ([#2666](https://github.com/betagouv/csplab/pull/2666))
- Renomme le bouton d'ajout d'étape ([#2695](https://github.com/betagouv/csplab/pull/2695))
- Nomme un agent en attente par email ([#2700](https://github.com/betagouv/csplab/pull/2700))
- Met au pluriel le titre de la colonne des messages ([#2670](https://github.com/betagouv/csplab/pull/2670))
- Traduit OperationOrganismeRefusee en 403 au détail ([#2744](https://github.com/betagouv/csplab/pull/2744))
- Trie par clé les candidatures verrouillées en lot ([#2746](https://github.com/betagouv/csplab/pull/2746))
- Pas d'audit d'étape pour un lot sans déplacement ([#2747](https://github.com/betagouv/csplab/pull/2747))
- Garde la date d'origine d'un agent déjà révoqué ([#2750](https://github.com/betagouv/csplab/pull/2750))


### Referentiel

#### <!-- 1 --> Added

- Crée la table des emplois de référence et la relie aux métiers ([#2766](https://github.com/betagouv/csplab/pull/2766))

#### <!-- 2 --> Modified

- Retire IBatchUpdate et IUnitOfWork ([#2719](https://github.com/betagouv/csplab/pull/2719))


### Tooling

#### <!-- 1 --> Added

- Affiche les secrets de démo et de prod à recopier dans Vaultwarden ([#2626](https://github.com/betagouv/csplab/pull/2626))
- Ajoute un environnement mise optionnel pour portless ([#2692](https://github.com/betagouv/csplab/pull/2692))

#### <!-- 4 --> Documentation

- Ajoute deux ADR, format des décisions et rangement des docs ([#2652](https://github.com/betagouv/csplab/pull/2652))


## [0.7.0] - 2026-11-23

### Candidatures

#### <!-- 1 --> Added

- Signale les nouveaux messages des candidats ([#2165](https://github.com/betagouv/csplab/pull/2165))
- N'affiche les actions d'une note qu'à son auteur ([#2343](https://github.com/betagouv/csplab/pull/2343))
- Réserve le changement d'étape aux recruteurs ([#2345](https://github.com/betagouv/csplab/pull/2345))
- Répond 304 sans charger la liste des candidatures quand elle n'a pas changé ([#2360](https://github.com/betagouv/csplab/pull/2360))
- Empêche les données candidats de rester dans le cache du navigateur ([#2510](https://github.com/betagouv/csplab/pull/2510))


### Design-system

#### <!-- 1 --> Added

- Ajoute les variables de rôle des rayons et le thème DSFR strict ([#2444](https://github.com/betagouv/csplab/pull/2444))

#### <!-- 2 --> Modified

- Ajoute la règle de nommage des variables CSS par rôle et son test ([#2409](https://github.com/betagouv/csplab/pull/2409))
- Réunit dans table.ts la règle de valeur vide des cellules ([#2413](https://github.com/betagouv/csplab/pull/2413))
- Ajoute un type générique aux valeurs de CspSelect et CspRadioGroup ([#2411](https://github.com/betagouv/csplab/pull/2411))
- Ajoute les variables de rôle des filets et du gris neutre ([#2426](https://github.com/betagouv/csplab/pull/2426))
- Ajoute les variables de rôle des champs et des contrôles ([#2427](https://github.com/betagouv/csplab/pull/2427))
- Ajoute les variables de rôle des surfaces et du kanban ([#2428](https://github.com/betagouv/csplab/pull/2428))

#### <!-- 3 --> Fixed

- Donne un nom accessible au lien de retour de l'en-tête ([#2418](https://github.com/betagouv/csplab/pull/2418))


### Identite

#### <!-- 1 --> Added

- Permet de révoquer les jetons ou de désactiver un compte API depuis l'admin ([#2332](https://github.com/betagouv/csplab/pull/2332))

#### <!-- 2 --> Modified

- Retire is_staff et organisme_roles de /me ([#2367](https://github.com/betagouv/csplab/pull/2367))

#### <!-- 3 --> Fixed

- Ferme la session ProConnect après un échec de connexion ([#2391](https://github.com/betagouv/csplab/pull/2391))


### Ingestion

#### <!-- 1 --> Added

- Expose actif et le référentiel des métiers, ajoute des filtres ([#2351](https://github.com/betagouv/csplab/pull/2351))
- Rattache les logs et erreurs Sentry au webhook traité ([#2370](https://github.com/betagouv/csplab/pull/2370))
- Enregistre le statut de traitement de chaque webhook ([#2372](https://github.com/betagouv/csplab/pull/2372))
- Ajoute un titre à chaque changement du changelog de l'API ([#2354](https://github.com/betagouv/csplab/pull/2354))
- Affiche le titre de chaque changement sur la page du changelog de l'API ([#2355](https://github.com/betagouv/csplab/pull/2355))
- Ajoute le titre des changements au JSON et au flux Atom du changelog ([#2356](https://github.com/betagouv/csplab/pull/2356))

#### <!-- 3 --> Fixed

- Retente les erreurs transitoires et ne journalise qu'une fois chaque échec ([#2371](https://github.com/betagouv/csplab/pull/2371))
- Supprime les localisations incohérentes avec leur pays et l'impose en base ([#2508](https://github.com/betagouv/csplab/pull/2508))


### Messages

#### <!-- 1 --> Added

- Signale les conversations non lues ([#2172](https://github.com/betagouv/csplab/pull/2172))


### Recruteur

#### <!-- 1 --> Added

- Supprime une étiquette depuis la croix de sa pastille ([#2399](https://github.com/betagouv/csplab/pull/2399))
- Expose les étiquettes dans la liste des notes ([#2393](https://github.com/betagouv/csplab/pull/2393))
- Filtre la liste des organismes par nom ou siret ([#2402](https://github.com/betagouv/csplab/pull/2402))
- Liste les étiquettes des agents d'un recrutement ([#2398](https://github.com/betagouv/csplab/pull/2398))
- Journalise la pose et le retrait d'étiquette de note ([#2421](https://github.com/betagouv/csplab/pull/2421))
- Lit les actions du staff dans le détail de l'organisme ([#2347](https://github.com/betagouv/csplab/pull/2347))
- Pose une étiquette sur une candidature ([#2417](https://github.com/betagouv/csplab/pull/2417))
- Pagine la liste des organismes côté serveur ([#2424](https://github.com/betagouv/csplab/pull/2424))
- Retire une étiquette d'une candidature ([#2420](https://github.com/betagouv/csplab/pull/2420))
- Pose et retire une étiquette sur une note ([#2437](https://github.com/betagouv/csplab/pull/2437))
- Limite l'ajout d'un agent par un responsable aux rôles autorisés ([#2432](https://github.com/betagouv/csplab/pull/2432))
- Expose le droit de nommer un responsable ([#2453](https://github.com/betagouv/csplab/pull/2453))
- Ne propose le rôle responsable qu'à qui peut le nommer ([#2458](https://github.com/betagouv/csplab/pull/2458))
- Journalise pose et retrait d'étiquette de candidature ([#2441](https://github.com/betagouv/csplab/pull/2441))
- Pose et retire l'étiquette d'un membre d'équipe ([#2446](https://github.com/betagouv/csplab/pull/2446))
- Expose les étiquettes dans la liste des candidatures ([#2465](https://github.com/betagouv/csplab/pull/2465))
- Intègre l'affichage des étiquettes sur le kanban et la liste ([#2487](https://github.com/betagouv/csplab/pull/2487))
- Répond 304 quand une réponse de l'API recruteur n'a pas changé ([#2359](https://github.com/betagouv/csplab/pull/2359))
- Intègre la pose et le retrait des étiquettes d'une candidature ([#2479](https://github.com/betagouv/csplab/pull/2479))

#### <!-- 2 --> Modified

- Simplifie les actions sur les agents et membres ([#2378](https://github.com/betagouv/csplab/pull/2378))
- Harmonise la signature des mutations API ([#2380](https://github.com/betagouv/csplab/pull/2380))
- Porte les règles de pose d'étiquette au manager ([#2407](https://github.com/betagouv/csplab/pull/2407))
- Réunit les formulaires de note et le nom d'une personne ([#2414](https://github.com/betagouv/csplab/pull/2414))
- Remplace le choix d'étape recodé du kanban par CspRadioGroup ([#2412](https://github.com/betagouv/csplab/pull/2412))
- Retire is staff et organisme roles du front ([#2362](https://github.com/betagouv/csplab/pull/2362))
- Convertit update_recrutement_etapes en service ([#2435](https://github.com/betagouv/csplab/pull/2435))
- Mutualise la récupération du modèle lié d'une relation ([#2567](https://github.com/betagouv/csplab/pull/2567))
- Passe les agents d'organisme en services ([#2489](https://github.com/betagouv/csplab/pull/2489))
- Convertit change_etape_candidatures en service ([#2475](https://github.com/betagouv/csplab/pull/2475))
- Range les onglets routés dans views/ ([#2520](https://github.com/betagouv/csplab/pull/2520))
- Sépare l'onglet étapes de la liste des étapes ([#2521](https://github.com/betagouv/csplab/pull/2521))
- Retire le conteneur recruteur et son code mort ([#2571](https://github.com/betagouv/csplab/pull/2571))

#### <!-- 3 --> Fixed

- Ouvre directement le motif de refus après « Refuser » en lot ([#2400](https://github.com/betagouv/csplab/pull/2400))
- Verrouille l'étiquette avant de la supprimer ([#2408](https://github.com/betagouv/csplab/pull/2408))
- Corrige le type publié de la valeur d'un motif de refus ([#2410](https://github.com/betagouv/csplab/pull/2410))
- Attend le droit d'accès avant d'afficher les étapes d'un recrutement ([#2415](https://github.com/betagouv/csplab/pull/2415))
- Corrige l'affichage d'un échec d'enregistrement dans la liste des étapes ([#2416](https://github.com/betagouv/csplab/pull/2416))
- Initialise les étapes par défaut d'un organisme ([#2431](https://github.com/betagouv/csplab/pull/2431))
- Aligne le chargement du recrutement sur #2435 ([#2472](https://github.com/betagouv/csplab/pull/2472))


### Tooling

#### <!-- 4 --> Documentation

- Ajoute l'ADR de la stratégie de tests du front ([#2419](https://github.com/betagouv/csplab/pull/2419))
- Propose la granularité des écrans du front dans un ADR ([#2449](https://github.com/betagouv/csplab/pull/2449))


## [0.6.0] - 2026-11-10

### Candidatures

#### <!-- 1 --> Added

- Notes privées ([#2116](https://github.com/betagouv/csplab/pull/2116))
- Notes edition en place ([#2149](https://github.com/betagouv/csplab/pull/2149))
- Intègre le CV pleine hauteur et l'ouverture des documents du panneau ([#2125](https://github.com/betagouv/csplab/pull/2125))
- Affiche et modifie le motif de refus d'une candidature ([#2183](https://github.com/betagouv/csplab/pull/2183))

#### <!-- 2 --> Modified

- Considère une saisie quittée par défaut ([#2146](https://github.com/betagouv/csplab/pull/2146))


### Design-system

#### <!-- 1 --> Added

- Met à jour le mouvement et les ombres de l'ui ([#2124](https://github.com/betagouv/csplab/pull/2124))
- Intègre la palette des étiquettes et le composant CspLabel ([#2198](https://github.com/betagouv/csplab/pull/2198))

#### <!-- 2 --> Modified

- Ajoute les variables de mouvement et d'ombre par rôle ([#2123](https://github.com/betagouv/csplab/pull/2123))

#### <!-- 3 --> Fixed

- Corrige le contraste des radios et des cases à cocher ([#1958](https://github.com/betagouv/csplab/pull/1958))
- Corrige le contraste de l'interrupteur ([#1959](https://github.com/betagouv/csplab/pull/1959))
- Accepte une icône à côté du libellé dans CspButton ([#2307](https://github.com/betagouv/csplab/pull/2307))


### Identite

#### <!-- 1 --> Added

- Rattache un utilisateur à une source existante via create_user_with_source ([#2246](https://github.com/betagouv/csplab/pull/2246))
- Renseigne dans l'admin les réseaux autorisés d'un compte API ([#2324](https://github.com/betagouv/csplab/pull/2324))
- Restreint les comptes API à leurs réseaux autorisés ([#2325](https://github.com/betagouv/csplab/pull/2325))

#### <!-- 2 --> Modified

- Partage le contrôle d'appartenance d'une IP à des plages ([#2323](https://github.com/betagouv/csplab/pull/2323))


### Ingestion

#### <!-- 0 --> Breaking Changes

- Passe les listes d'offres et de métiers sur la pagination DRF ([#2067](https://github.com/betagouv/csplab/pull/2067))
- Refuse un organisme Talentsoft inconnu ou envoyé en JWT dans l'API d'offres ([#2069](https://github.com/betagouv/csplab/pull/2069))
- Vérifie la cohérence du domaine avec le métier dans l'API d'offres ([#2086](https://github.com/betagouv/csplab/pull/2086))
- Restreint documents_requis à une liste de documents et l'expose dans fake-ts ([#2091](https://github.com/betagouv/csplab/pull/2091))
- Enregistre toutes les catégories d'une offre ([#2108](https://github.com/betagouv/csplab/pull/2108))
- Rejette les offres sans catégorie ([#2143](https://github.com/betagouv/csplab/pull/2143))
- Accepte competences_requises en texte Markdown dans l'API offres ([#2157](https://github.com/betagouv/csplab/pull/2157))
- Retire conditions.complements de l'API offres ([#2162](https://github.com/betagouv/csplab/pull/2162))
- Déclare conditions.bases_legales en texte Markdown dans l'API offres ([#2166](https://github.com/betagouv/csplab/pull/2166))
- Renvoie region et departement à null hors de France dans l'API v1 ([#2236](https://github.com/betagouv/csplab/pull/2236))
- Rejette les offres dont le pays est un territoire d'outre-mer ([#2313](https://github.com/betagouv/csplab/pull/2313))

#### <!-- 1 --> Added

- Renseigne documents_requis depuis Talentsoft ([#2092](https://github.com/betagouv/csplab/pull/2092))
- Initialise Sentry dans tous les scripts d'ingestion ([#2178](https://github.com/betagouv/csplab/pull/2178))
- Rend titre_long facultatif dans offres/creer_modifier ([#2229](https://github.com/betagouv/csplab/pull/2229))
- N'envoie plus le titre dans titre_long ([#2230](https://github.com/betagouv/csplab/pull/2230))
- Reprend le diplôme d'État Talentsoft dans criteres.diplome ([#2289](https://github.com/betagouv/csplab/pull/2289))
- Déduit le département chef-lieu des offres en France sans département ([#2317](https://github.com/betagouv/csplab/pull/2317))
- Exige que chaque fragment du changelog de l'API cite ses routes ([#2295](https://github.com/betagouv/csplab/pull/2295))
- Publie le changelog de l'API sur une page filtrable ([#2296](https://github.com/betagouv/csplab/pull/2296))
- Publie le changelog de l'API en Markdown, JSON et Atom ([#2297](https://github.com/betagouv/csplab/pull/2297))
- Publie le guide de l'API en Markdown et un /llms.txt pour les agents ([#2298](https://github.com/betagouv/csplab/pull/2298))
- Déduit les métiers à plusieurs domaines depuis /api/v1/metiers ([#2346](https://github.com/betagouv/csplab/pull/2346))

#### <!-- 2 --> Modified

- Ne cherche plus par nom le SIRET des bureaux et sous-directions DILA ([#2187](https://github.com/betagouv/csplab/pull/2187))
- Passe la liste des métiers en Django idiomatique (ADR-009) ([#2349](https://github.com/betagouv/csplab/pull/2349))

#### <!-- 3 --> Fixed

- Déduit la zone géographique d'une offre depuis son département ([#2097](https://github.com/betagouv/csplab/pull/2097))
- Ne déduit plus le domaine du préfixe du code métier ([#2118](https://github.com/betagouv/csplab/pull/2118))
- Rattrape la zone géographique des offres Talentsoft déjà publiées ([#2139](https://github.com/betagouv/csplab/pull/2139))
- Attribue un SIRET partagé entre référentiels au référentiel qui fait foi ([#2144](https://github.com/betagouv/csplab/pull/2144))
- Attribue les SIRET DILA via un mapping vérifié et répare la hiérarchie ([#2148](https://github.com/betagouv/csplab/pull/2148))
- Convertit les compétences attendues Talentsoft en Markdown ([#2160](https://github.com/betagouv/csplab/pull/2160))
- Convertit le fondement juridique Talentsoft en Markdown ([#2167](https://github.com/betagouv/csplab/pull/2167))
- Relance le chargement des sources au démarrage si le web ne répond pas ([#2177](https://github.com/betagouv/csplab/pull/2177))
- Localise les offres des collectivités d'outre-mer saisies comme un pays ([#2209](https://github.com/betagouv/csplab/pull/2209))
- Accepte les offres localisées hors de France dans l'API v1 ([#2210](https://github.com/betagouv/csplab/pull/2210))
- Localise les offres Talentsoft à l'étranger ([#2211](https://github.com/betagouv/csplab/pull/2211))
- Garde les départements 08 et 09 en chaînes dans le schéma OpenAPI ([#2224](https://github.com/betagouv/csplab/pull/2224))
- Rend unique le slug des sources ([#2251](https://github.com/betagouv/csplab/pull/2251))
- Envoie region et departement à null hors de France ([#2237](https://github.com/betagouv/csplab/pull/2237))
- Signale les offres Talentsoft à plusieurs lieux ([#2262](https://github.com/betagouv/csplab/pull/2262))
- Rejette la quotité de temps de travail saisie comme diplôme d'État ([#2285](https://github.com/betagouv/csplab/pull/2285))

#### <!-- 4 --> Documentation

- Aligne l'annexe Talentsoft du guide API sur le code ([#2156](https://github.com/betagouv/csplab/pull/2156))
- Documente chaque champ de offres/creer_modifier dans le schéma OpenAPI ([#2306](https://github.com/betagouv/csplab/pull/2306))


### Recruteur

#### <!-- 0 --> Breaking Changes

- Paginer la liste des organismes pour un staff ([#2197](https://github.com/betagouv/csplab/pull/2197))

#### <!-- 1 --> Added

- Distingue notes d'équipe et notes personnelles ([#2096](https://github.com/betagouv/csplab/pull/2096))
- Ajoute la bascule de visibilité d'une note ([#2099](https://github.com/betagouv/csplab/pull/2099))
- Aligne la barre d'action du kanban sur celle des tableaux ([#2114](https://github.com/betagouv/csplab/pull/2114))
- Sème la démo sur huit organismes avec des CV variés ([#2111](https://github.com/betagouv/csplab/pull/2111))
- Sème des notes d'appel et d'entretien dans la démo ([#2115](https://github.com/betagouv/csplab/pull/2115))
- Sème les fils de messagerie de la démo ([#2120](https://github.com/betagouv/csplab/pull/2120))
- Ajoute la réponse automatique des candidats fictifs ([#2128](https://github.com/betagouv/csplab/pull/2128))
- Pose une étiquette sur une note ([#2133](https://github.com/betagouv/csplab/pull/2133))
- Ajoute la Caisse des dépôts au jeu de démo ([#2147](https://github.com/betagouv/csplab/pull/2147))
- Retire une étiquette d'une note ([#2135](https://github.com/betagouv/csplab/pull/2135))
- Recherche les organismes par nom sans tenir compte des accents ([#2141](https://github.com/betagouv/csplab/pull/2141))
- Intègre la modification des droits d'accès d'un membre dans un panneau ([#2127](https://github.com/betagouv/csplab/pull/2127))
- Remplace le vocabulaire membre par compte utilisateur dans l'organisme ([#2193](https://github.com/betagouv/csplab/pull/2193))
- Corrige les libellés, confirme l'envoi d'un message et le changement d'étape ([#2129](https://github.com/betagouv/csplab/pull/2129))
- Expose le motif de refus dans le détail candidature ([#2182](https://github.com/betagouv/csplab/pull/2182))
- Assigne un responsable depuis la ligne d'un recrutement ([#2185](https://github.com/betagouv/csplab/pull/2185))
- Ajoute ONACVG, Conseil d'État et AEFE au jeu de démo ([#2203](https://github.com/betagouv/csplab/pull/2203))
- Intègre la modification d'une étiquette ([#2200](https://github.com/betagouv/csplab/pull/2200))
- Actions autorisées dans la liste des organismes ([#2222](https://github.com/betagouv/csplab/pull/2222))
- Actions autorisées dans un recrutement / candidature ([#2232](https://github.com/betagouv/csplab/pull/2232))
- Ajoute la recherche d'organismes par nom pour un staff ([#2214](https://github.com/betagouv/csplab/pull/2214))
- Conditionne le menu d'un organisme à ses actions ([#2249](https://github.com/betagouv/csplab/pull/2249))
- Intègre la page d'accueil de l'organisme ([#2271](https://github.com/betagouv/csplab/pull/2271))
- Expose les actions autorisées de chaque note ([#2257](https://github.com/betagouv/csplab/pull/2257))
- Ajoute les étapes à la vue liste d'un recrutement ([#2269](https://github.com/betagouv/csplab/pull/2269))
- Expose les étiquettes d'une note ([#2277](https://github.com/betagouv/csplab/pull/2277))
- Expose les actions autorisées d'un organisme ([#2286](https://github.com/betagouv/csplab/pull/2286))
- Renseigne les messages non lus des recrutements ([#2327](https://github.com/betagouv/csplab/pull/2327))
- Historise les volumes de candidatures, recrutements et membres ([#2339](https://github.com/betagouv/csplab/pull/2339))
- Historise les indicateurs de collaboration et de dossier ([#2340](https://github.com/betagouv/csplab/pull/2340))
- Historise les indicateurs d'étiquettes et d'organisation ([#2341](https://github.com/betagouv/csplab/pull/2341))

#### <!-- 2 --> Modified

- Mise à jour des routes des recrutements actifs et archivés ([#2192](https://github.com/betagouv/csplab/pull/2192))
- Compte agents et offres par sous-requête dans la liste des organismes ([#2215](https://github.com/betagouv/csplab/pull/2215))
- S'appuie sur les actions autorisées dans le front ([#2240](https://github.com/betagouv/csplab/pull/2240))
- Cherche les organismes du sélecteur staff au serveur ([#2248](https://github.com/betagouv/csplab/pull/2248))
- Simplifie la lecture du détail d'un organisme ([#2279](https://github.com/betagouv/csplab/pull/2279))
- Simplifie la mise à jour d'un organisme ([#2281](https://github.com/betagouv/csplab/pull/2281))
- Alimente le kanban depuis la vue liste ([#2308](https://github.com/betagouv/csplab/pull/2308))
- Prend les étapes des candidatures dans la vue liste ([#2310](https://github.com/betagouv/csplab/pull/2310))
- Retire la requête kanban du front ([#2312](https://github.com/betagouv/csplab/pull/2312))
- Renomme le type des colonnes du kanban ([#2314](https://github.com/betagouv/csplab/pull/2314))
- Supprime la vue kanban d'un recrutement ([#2315](https://github.com/betagouv/csplab/pull/2315))
- Réécrit le calcul des statistiques quotidiennes en style ADR-009 ([#2337](https://github.com/betagouv/csplab/pull/2337))
- Renomme les métriques quotidiennes en français ([#2338](https://github.com/betagouv/csplab/pull/2338))

#### <!-- 3 --> Fixed

- Corrige la sélection en lot du kanban et des recrutements ([#2121](https://github.com/betagouv/csplab/pull/2121))
- Ignorer les offres archivées dans la liste des organismes ([#2217](https://github.com/betagouv/csplab/pull/2217))
- Reprend les retours de revue du jeu de démo ([#2213](https://github.com/betagouv/csplab/pull/2213))
- Masque les actions de recrutement non autorisées ([#2241](https://github.com/betagouv/csplab/pull/2241))
- Affiche tous les organismes au-delà de 1000 ([#2252](https://github.com/betagouv/csplab/pull/2252))
- Ajoute un écran d'erreur quand le compte ne se charge pas ([#2278](https://github.com/betagouv/csplab/pull/2278))
- Compte les candidatures sélectionnées dans le kanban ([#2316](https://github.com/betagouv/csplab/pull/2316))


### Referentiel

#### <!-- 0 --> Breaking Changes

- Stocke toutes les localisations d'une offre ([#2263](https://github.com/betagouv/csplab/pull/2263))
- Expose et recherche toutes les localisations d'une offre ([#2264](https://github.com/betagouv/csplab/pull/2264))
- Renseigne parentCode dans les référentiels de lieux de fake-ts ([#2270](https://github.com/betagouv/csplab/pull/2270))
- Expose dans fake-ts les champs d'offre déjà enregistrés ([#2283](https://github.com/betagouv/csplab/pull/2283))

#### <!-- 1 --> Added

- Impose en base au moins une catégorie par offre ([#2179](https://github.com/betagouv/csplab/pull/2179))
- Ajoute Saint-Barthélemy et Saint-Martin aux collectivités d'outre-mer ([#2208](https://github.com/betagouv/csplab/pull/2208))
- Renseigne geographicalLocation avec la zone des lieux dans fake-ts ([#2268](https://github.com/betagouv/csplab/pull/2268))
- Ajoute le référentiel Talentsoft des diplômes d'État ([#2288](https://github.com/betagouv/csplab/pull/2288))
- Expose le diplôme d'État dans fake-ts comme Talentsoft ([#2290](https://github.com/betagouv/csplab/pull/2290))
- Renvoie dans fake-ts un diplôme libre de criteres.diplome ([#2305](https://github.com/betagouv/csplab/pull/2305))
- Renseigne le référentiel des métiers au chargement ([#2350](https://github.com/betagouv/csplab/pull/2350))

#### <!-- 2 --> Modified

- Retire les colonnes de localisation de la table offers ([#2265](https://github.com/betagouv/csplab/pull/2265))

#### <!-- 3 --> Fixed

- Réaligne le domaine des offres incohérentes avec leur métier ([#2117](https://github.com/betagouv/csplab/pull/2117))

#### <!-- 4 --> Documentation

- Documente le passage de l'API vacancies Talentsoft à l'API v1 ([#2302](https://github.com/betagouv/csplab/pull/2302))
- Documente les diplômes d'État conseillés pour criteres.diplome ([#2303](https://github.com/betagouv/csplab/pull/2303))
- Documente l'identification des lieux de fake-ts par clientCode ([#2344](https://github.com/betagouv/csplab/pull/2344))


### Tooling

#### <!-- 1 --> Added

- Restaure la base ingestion depuis la démo ou la prod via le CLI Scalingo ([#2190](https://github.com/betagouv/csplab/pull/2190))

#### <!-- 2 --> Modified

- Partage la configuration Postgres locale entre web et ingestion ([#2189](https://github.com/betagouv/csplab/pull/2189))

#### <!-- 3 --> Fixed

- Affiche la compatibilité sous chaque changement du changelog de l'API ([#2151](https://github.com/betagouv/csplab/pull/2151))


## [0.5.0] - 2026-10-27

### Candidatures

#### <!-- 1 --> Added

- Modifier une note ([#2098](https://github.com/betagouv/csplab/pull/2098))
- Supprimer une note ([#2100](https://github.com/betagouv/csplab/pull/2100))

#### <!-- 2 --> Modified

- Centralise le passage par le motif de refus ([#1926](https://github.com/betagouv/csplab/pull/1926))
- Déplace la clé des activités dans queryKeys ([#1978](https://github.com/betagouv/csplab/pull/1978))
- Formateur nom candidat ([#1979](https://github.com/betagouv/csplab/pull/1979))


### Identite

#### <!-- 1 --> Added

- Lister les actions autorisées pour un agent (partie 1) ([#2007](https://github.com/betagouv/csplab/pull/2007))
- Lister les actions autorisées pour un agent (partie 2) ([#2011](https://github.com/betagouv/csplab/pull/2011))
- Lister les actions autorisées par recrutement pour un agent ([#2037](https://github.com/betagouv/csplab/pull/2037))

#### <!-- 2 --> Modified

- Convertit create_candidat (ADR-009) ([#1922](https://github.com/betagouv/csplab/pull/1922))
- Convertit create_agent (ADR-009) ([#1940](https://github.com/betagouv/csplab/pull/1940))
- Convertit get_utilisateur_details (ADR-009) ([#1877](https://github.com/betagouv/csplab/pull/1877))
- Retire la chaîne OrganismeRole devenue morte ([#1928](https://github.com/betagouv/csplab/pull/1928))
- Retire la chaîne de création du candidat morte ([#1931](https://github.com/betagouv/csplab/pull/1931))

#### <!-- 3 --> Fixed

- Limite les requêtes anonymes par X-Real-IP ([#1964](https://github.com/betagouv/csplab/pull/1964))
- N'émet les en-têtes X-RateLimit-* que pour les vues limitées ([#1966](https://github.com/betagouv/csplab/pull/1966))
- Set session lifetime to 24h for RGAA 13.1 ([#1970](https://github.com/betagouv/csplab/pull/1970))
- Retire les organismes supprimés de /utilisateur/me ([#1998](https://github.com/betagouv/csplab/pull/1998))


### Ingestion

#### <!-- 0 --> Breaking Changes

- Affiche les descriptions des offres en Markdown ([#2008](https://github.com/betagouv/csplab/pull/2008))
- Exige un lien Legifrance pour l'avis de vacance de l'API ([#2043](https://github.com/betagouv/csplab/pull/2043))
- Franciser le champ code_emploi_csp de GET /api/v1/metiers ([#2051](https://github.com/betagouv/csplab/pull/2051))
- Rejette une région et un département incohérents dans l'API d'offres ([#2076](https://github.com/betagouv/csplab/pull/2076))
- Rejette un code pays qui n'est pas en majuscules dans l'API d'offres ([#2073](https://github.com/betagouv/csplab/pull/2073))
- Rejette un code pays invalide dans l'API organismes ([#2084](https://github.com/betagouv/csplab/pull/2084))

#### <!-- 1 --> Added

- Change le format des contacts de l'offre ([#1935](https://github.com/betagouv/csplab/pull/1935))
- Renseigne les contacts de l'offre depuis Talentsoft ([#1936](https://github.com/betagouv/csplab/pull/1936))
- Ajoute le champ email_candidature à l'offre ([#1944](https://github.com/betagouv/csplab/pull/1944))
- Renseigne email_candidature depuis Talentsoft ([#1946](https://github.com/betagouv/csplab/pull/1946))
- Fait passer les appels ingestion → web par le réseau privé Scalingo ([#1974](https://github.com/betagouv/csplab/pull/1974))
- Enregistre et expose la date de fin de publication des offres ([#1990](https://github.com/betagouv/csplab/pull/1990))
- Conserve la mise en forme des descriptions en Markdown ([#1996](https://github.com/betagouv/csplab/pull/1996))
- Ouvre /fret sans authentification derrière un feature flag ([#2004](https://github.com/betagouv/csplab/pull/2004))
- Renvoie les descriptions en HTML dans l'API fake-ts ([#2024](https://github.com/betagouv/csplab/pull/2024))
- Ingère trois champs personnalisés Talentsoft lus par WordPress ([#2032](https://github.com/betagouv/csplab/pull/2032))

#### <!-- 2 --> Modified

- Rend le guide API avec markdown-it-py et retire la dépendance markdown ([#2026](https://github.com/betagouv/csplab/pull/2026))

#### <!-- 3 --> Fixed

- Renvoie une 403 pour une source non autorisée ([#1941](https://github.com/betagouv/csplab/pull/1941))
- Rend Qdrant optionnel et fiabilise l'archivage d'offre ([#1955](https://github.com/betagouv/csplab/pull/1955))
- Fiabilise l'adresse IP des journaux d'API ([#1963](https://github.com/betagouv/csplab/pull/1963))
- Plafonne la taille de page des API paginées ([#1967](https://github.com/betagouv/csplab/pull/1967))
- Écoute sur 0.0.0.0 pour le réseau privé Scalingo ([#1989](https://github.com/betagouv/csplab/pull/1989))
- Renvoie la description de l'organisme dans l'API fake-ts ([#2028](https://github.com/betagouv/csplab/pull/2028))
- Rend latitude et longitude facultatives dans l'API offres ([#2082](https://github.com/betagouv/csplab/pull/2082))
- Corrige la région et le département des offres d'outre-mer et ARS ([#2077](https://github.com/betagouv/csplab/pull/2077))

#### <!-- 4 --> Documentation

- Documente le nombre de postes Talentsoft jamais renseigné ([#1983](https://github.com/betagouv/csplab/pull/1983))
- Documente les compétences Talentsoft jamais renseignées ([#1984](https://github.com/betagouv/csplab/pull/1984))
- Indique l'interface Fret de démo dans la documentation de l'API des offres ([#2019](https://github.com/betagouv/csplab/pull/2019))


### Messages

#### <!-- 1 --> Added

- Expose les conversations non lues dans l'API ([#1971](https://github.com/betagouv/csplab/pull/1971))
- Calcule le marqueur lu/non lu des conversations ([#1981](https://github.com/betagouv/csplab/pull/1981))
- Marque une conversation comme lue lors de l'affichage des messages ([#1973](https://github.com/betagouv/csplab/pull/1973))


### Recruteur

#### <!-- 1 --> Added

- Ajoute un seed de démo sur un organisme existant ([#1949](https://github.com/betagouv/csplab/pull/1949))
- Alimente la liste des superviseurs des organismes ([#1917](https://github.com/betagouv/csplab/pull/1917))
- Ajoute le modèle des étiquettes et leurs liaisons ([#1993](https://github.com/betagouv/csplab/pull/1993))
- Calcule les conversations non lues par candidature ([#1999](https://github.com/betagouv/csplab/pull/1999))
- Ajoute les règles et services des étiquettes ([#2044](https://github.com/betagouv/csplab/pull/2044))
- Liste et crée les étiquettes d'un organisme ([#2022](https://github.com/betagouv/csplab/pull/2022))
- Modifie le libellé et la couleur d'une étiquette ([#2036](https://github.com/betagouv/csplab/pull/2036))
- Ajoute un sélecteur d'espace et adapte le rail au rôle dans l'organisme ([#2016](https://github.com/betagouv/csplab/pull/2016))
- Supprime une étiquette et compte ses poses ([#2047](https://github.com/betagouv/csplab/pull/2047))
- Expose le nombre de poses de chaque étiquette ([#2065](https://github.com/betagouv/csplab/pull/2065))
- Ajoute l'onglet des étiquettes dans les paramètres de l'organisme ([#2094](https://github.com/betagouv/csplab/pull/2094))

#### <!-- 2 --> Modified

- Convertit le service get_recrutement_detail dans le style ADR-009 ([#1808](https://github.com/betagouv/csplab/pull/1808))
- Convertit le service `list_organismes` en style ADR-009 ([#1916](https://github.com/betagouv/csplab/pull/1916))
- Mutualise l'ajout d'un agent trouvé par email ([#1882](https://github.com/betagouv/csplab/pull/1882))
- Retire le code redondant ([#1976](https://github.com/betagouv/csplab/pull/1976))
- Formateurs nom agent ([#1980](https://github.com/betagouv/csplab/pull/1980))
- Les services ADR-009 reçoivent request.user ([#1988](https://github.com/betagouv/csplab/pull/1988))
- Convertit le service create_organisme en style ADR-009 ([#1923](https://github.com/betagouv/csplab/pull/1923))
- Les services de messagerie reçoivent request.user ([#2005](https://github.com/betagouv/csplab/pull/2005))
- Handle OrganismeView exception in ADR-009 style ([#2003](https://github.com/betagouv/csplab/pull/2003))
- Convertir le service de liste des candidatures en ADR-009 ([#1995](https://github.com/betagouv/csplab/pull/1995))
- Nomme usecases et services en anglais (ADR-011) ([#2021](https://github.com/betagouv/csplab/pull/2021))
- Migre les listes de recrutements vers ADR-009 ([#2017](https://github.com/betagouv/csplab/pull/2017))
- Remplace les watch des panneaux de formulaire par une ouverture explicite ([#2095](https://github.com/betagouv/csplab/pull/2095))
- Simplifie la modification d'étiquette après revue ([#2083](https://github.com/betagouv/csplab/pull/2083))

#### <!-- 3 --> Fixed

- Un agent avec rôle recrutement peut gérer les agents de son recrutement ([#1809](https://github.com/betagouv/csplab/pull/1809))
- Corrige le style du sous-titre des recrutements ([#1977](https://github.com/betagouv/csplab/pull/1977))
- Exclut les organismes supprimés de la liste ([#1997](https://github.com/betagouv/csplab/pull/1997))
- Revert first name - last name in the superviseurs' organisme list ([#2001](https://github.com/betagouv/csplab/pull/2001))


### Referentiel

#### <!-- 1 --> Added

- Expose GET /api/v1/organismes en lecture ([#2055](https://github.com/betagouv/csplab/pull/2055))

#### <!-- 3 --> Fixed

- Exclut les métiers sans code_emploi_csp ([#2046](https://github.com/betagouv/csplab/pull/2046))

#### <!-- 4 --> Documentation

- Documente le lien entre metier et offer_family_code ([#2034](https://github.com/betagouv/csplab/pull/2034))


### Tooling

#### <!-- 4 --> Documentation

- Met à jour le gabarit des Pull Requests ([#1934](https://github.com/betagouv/csplab/pull/1934))
- Ajoute l'ADR 011 sur la langue des identifiants et un glossaire métier ([#1893](https://github.com/betagouv/csplab/pull/1893))


## [0.4.0] - 2026-10-13

### Candidatures

#### <!-- 1 --> Added

- Intègre les dernières activités au panneau de candidature ([#1607](https://github.com/betagouv/csplab/pull/1607))
- Intègre l'historique d'activité au panneau de candidature ([#1668](https://github.com/betagouv/csplab/pull/1668))
- Ouvre le panneau de candidature depuis la vue liste ([#1750](https://github.com/betagouv/csplab/pull/1750))
- Afficher la liste des notes ([#1790](https://github.com/betagouv/csplab/pull/1790))
- Ajouter une note ([#1805](https://github.com/betagouv/csplab/pull/1805))
- Fait défiler la colonne jusqu'à la carte déposée ([#1895](https://github.com/betagouv/csplab/pull/1895))

#### <!-- 3 --> Fixed

- Affiche un message quand le CV ne peut pas être chargé ([#1604](https://github.com/betagouv/csplab/pull/1604))
- Charge toutes les candidatures dans la vue liste ([#1752](https://github.com/betagouv/csplab/pull/1752))
- Limite la sélection du kanban aux candidatures affichées ([#1753](https://github.com/betagouv/csplab/pull/1753))
- Entete panneau candidature ([#1860](https://github.com/betagouv/csplab/pull/1860))


### Design-system

#### <!-- 3 --> Fixed

- Haut de page sticky ([#1892](https://github.com/betagouv/csplab/pull/1892))


### Identite

#### <!-- 1 --> Added

- Trace la création d'un profil agent ([#1602](https://github.com/betagouv/csplab/pull/1602))
- Trace la création d'un profil candidat ([#1641](https://github.com/betagouv/csplab/pull/1641))
- Suppression de l'authent par email/password vers l'ATS ([#1642](https://github.com/betagouv/csplab/pull/1642))
- Log des tentatives de connexion  ([#1651](https://github.com/betagouv/csplab/pull/1651))
- Aligne les droits staff sur ceux du superviseur ([#1593](https://github.com/betagouv/csplab/pull/1593))
- Log en base les tentatives de connexion par canal d'accès ([#1660](https://github.com/betagouv/csplab/pull/1660))
- Scope les methodes d'authentification par endpoints ([#1673](https://github.com/betagouv/csplab/pull/1673))
- Redirect to request page after login ([#1767](https://github.com/betagouv/csplab/pull/1767))

#### <!-- 2 --> Modified

- OrganismePermissionService accepte request.user ([#1692](https://github.com/betagouv/csplab/pull/1692))
- Nettoyer les sessions expirées ([#1768](https://github.com/betagouv/csplab/pull/1768))

#### <!-- 3 --> Fixed

- Remove roles for proconnect claims ([#1721](https://github.com/betagouv/csplab/pull/1721))
- Coupe l'accès d'un agent révoqué de son organisme ([#1597](https://github.com/betagouv/csplab/pull/1597))
- Rend unique l'e-mail de UtilisateurDjangoFactory ([#1758](https://github.com/betagouv/csplab/pull/1758))
- Refuse l'accès à un organisme supprimé ([#1762](https://github.com/betagouv/csplab/pull/1762))
- Limite le débit des rejets Api-Key ([#1807](https://github.com/betagouv/csplab/pull/1807))


### Ingestion

#### <!-- 1 --> Added

- Récupère les champs Talentsoft manquants pour l'export UNIF ([#1697](https://github.com/betagouv/csplab/pull/1697))
- Enregistre et expose les champs de l'export UNIF des offres ([#1716](https://github.com/betagouv/csplab/pull/1716))
- Renomme les champs de contrat de l'API d'ingestion ([#1739](https://github.com/betagouv/csplab/pull/1739))
- Génère la référence d'une offre avec "auto" ([#1748](https://github.com/betagouv/csplab/pull/1748))
- Mappe vacance_poste et debut_vacance_poste ([#1812](https://github.com/betagouv/csplab/pull/1812))
- Enregistre et expose la date de vacance de poste côté web ([#1815](https://github.com/betagouv/csplab/pull/1815))
- Afficher les offres actives par source ([#1763](https://github.com/betagouv/csplab/pull/1763))
- Franciser les champs et filtres de GET /api/v1/offres ([#1847](https://github.com/betagouv/csplab/pull/1847))
- Franciser les champs de GET /api/v1/offres/sources/<source_id> ([#1848](https://github.com/betagouv/csplab/pull/1848))
- Franciser le champ de réponse de POST /api/v1/offres/archiver ([#1850](https://github.com/betagouv/csplab/pull/1850))
- Franciser la réponse de /api/v1/offres/creer_modifier ([#1852](https://github.com/betagouv/csplab/pull/1852))

#### <!-- 2 --> Modified

- Supprime les alias d'identifiants legacy de fake-ts ([#1676](https://github.com/betagouv/csplab/pull/1676))
- Renomme la nature de l'offre en offer_nature ([#1742](https://github.com/betagouv/csplab/pull/1742))

#### <!-- 3 --> Fixed

- Relance Flower en cas de crash ([#1627](https://github.com/betagouv/csplab/pull/1627))
- Enregistre l'erreur de publication d'une offre vers web ([#1633](https://github.com/betagouv/csplab/pull/1633))
- Associe les offres OFII au versant FPE ([#1639](https://github.com/betagouv/csplab/pull/1639))
- Enchaîne chargement, nettoyage et vectorisation des documents ([#1650](https://github.com/betagouv/csplab/pull/1650))
- Ajoute une contrainte d'unicité sur le code des corps ([#1652](https://github.com/betagouv/csplab/pull/1652))
- Aligne le DTO des offres Talentsoft sur la spec OpenAPI ([#1665](https://github.com/betagouv/csplab/pull/1665))
- Convertit les dates des tables raw en une seule réécriture par table ([#1717](https://github.com/betagouv/csplab/pull/1717))

#### <!-- 4 --> Documentation

- Ajoute un changelog à la documentation de l'API ([#1727](https://github.com/betagouv/csplab/pull/1727))
- Ajout de la correspondance entre les champs TS et ceux de l'API d'ingestion ([#1380](https://github.com/betagouv/csplab/pull/1380))
- Met à jour la correspondance entre le format TS et l'API v1 ([#1789](https://github.com/betagouv/csplab/pull/1789))
- Distingue le format Talentsoft de l'API fake-ts ([#1804](https://github.com/betagouv/csplab/pull/1804))


### Messages

#### <!-- 1 --> Added

- Répond dans une conversation d'une candidature ([#1664](https://github.com/betagouv/csplab/pull/1664))
- Joint des fichiers à un message ([#1666](https://github.com/betagouv/csplab/pull/1666))
- Demarrer une conversation ([#1678](https://github.com/betagouv/csplab/pull/1678))
- Connexion de la liste des conversations à la base de données ([#1681](https://github.com/betagouv/csplab/pull/1681))
- Connexion de la liste des messages d'une conversation à la base de données ([#1683](https://github.com/betagouv/csplab/pull/1683))
- Enregitrer une conversation créée en base de données ([#1720](https://github.com/betagouv/csplab/pull/1720))
- Enregistrer une réponse à une conversation en base de données ([#1735](https://github.com/betagouv/csplab/pull/1735))
- Resynchronise les conversations après un envoi ([#1747](https://github.com/betagouv/csplab/pull/1747))

#### <!-- 2 --> Modified

- Nettoyage des tests des services liées aux conversations ([#1737](https://github.com/betagouv/csplab/pull/1737))


### Organismes

#### <!-- 3 --> Fixed

- Affiche « Superviseur » pour le rôle d'organisme ([#1655](https://github.com/betagouv/csplab/pull/1655))


### Recruteur

#### <!-- 1 --> Added

- Ajout du modèle de base de données messagerie ([#1592](https://github.com/betagouv/csplab/pull/1592))
- Ajoute un seed de candidatures en volume ([#1751](https://github.com/betagouv/csplab/pull/1751))
- Réunit l'arbre des routes et titre chaque page ([#1861](https://github.com/betagouv/csplab/pull/1861))

#### <!-- 2 --> Modified

- Expose l'identifiant des serializers internes sous le nom uuid ([#1586](https://github.com/betagouv/csplab/pull/1586))
- Harmonise le nommage des routes en snake_case ([#1669](https://github.com/betagouv/csplab/pull/1669))
- Convertit la lecture des étapes d'organisme ([#1704](https://github.com/betagouv/csplab/pull/1704))
- Convertit l'initialisation des étapes d'organisme ([#1713](https://github.com/betagouv/csplab/pull/1713))
- Convertit la lecture des étapes d'un recrutement ([#1746](https://github.com/betagouv/csplab/pull/1746))
- Convertit init_recrutement_etapes (ADR-009) ([#1771](https://github.com/betagouv/csplab/pull/1771))
- Convertit update_organisme_steps (ADR-009) ([#1814](https://github.com/betagouv/csplab/pull/1814))
- Monte les onglets du recrutement et de l'organisme en routes ([#1862](https://github.com/betagouv/csplab/pull/1862))
- Ajoute un contrôle des dépendances entre features et range les clés de cache ([#1869](https://github.com/betagouv/csplab/pull/1869))
- Supprime OrganismeRecruteur.mettre_a_jour_etapes ([#1870](https://github.com/betagouv/csplab/pull/1870))

#### <!-- 3 --> Fixed

- Masque onglet équipe de recrutement si non autorisés ([#1656](https://github.com/betagouv/csplab/pull/1656))
- Aligne espacements et bords des composants par rôle ([#1677](https://github.com/betagouv/csplab/pull/1677))
- Corrige le kanban en erreur après modification d'étapes ([#1682](https://github.com/betagouv/csplab/pull/1682))
- Ordonne les étapes du domaine selon ordre_etapes ([#1691](https://github.com/betagouv/csplab/pull/1691))
- Rafraîchit le kanban après modification des étapes ([#1715](https://github.com/betagouv/csplab/pull/1715))
- Aligne les chiffres de la cellule candidatures ([#1857](https://github.com/betagouv/csplab/pull/1857))
- Répond 404 aux étapes d'un recrutement hors organisme ([#1865](https://github.com/betagouv/csplab/pull/1865))
- Refuse un uuid d'étape en double dans la séquence ([#1868](https://github.com/betagouv/csplab/pull/1868))
- Rafraîchit l'équipe et les agents après assignation ([#1879](https://github.com/betagouv/csplab/pull/1879))


### Referentiel

#### <!-- 0 --> Breaking Changes

- Supprime external_id des offres ([#1659](https://github.com/betagouv/csplab/pull/1659))

#### <!-- 3 --> Fixed

- Ajoute la modalité d'accès « Par voie du GISP » ([#1649](https://github.com/betagouv/csplab/pull/1649))


### Tooling

#### <!-- 2 --> Modified

- Saute le démarrage des services déjà lancés ([#1601](https://github.com/betagouv/csplab/pull/1601))
- Utilise un hasher MD5 dans les settings de test ([#1718](https://github.com/betagouv/csplab/pull/1718))

#### <!-- 3 --> Fixed

- Corrige les tâches mise des services locaux ([#1600](https://github.com/betagouv/csplab/pull/1600))
- Update commit message of upgrade deps script ([#1708](https://github.com/betagouv/csplab/pull/1708))
- Isole le verrou huey par worker xdist dans les tests ([#1734](https://github.com/betagouv/csplab/pull/1734))

#### <!-- 4 --> Documentation

- Reformat changelog per scopes ([#1630](https://github.com/betagouv/csplab/pull/1630))
- Ajoute une page d'aide et de contact à la documentation API ([#1920](https://github.com/betagouv/csplab/pull/1920))
- Place l'aide et contact en bas du menu de la doc API ([#1932](https://github.com/betagouv/csplab/pull/1932))


## [0.3.0] - 2026-09-30

### <!-- 1 --> Added

- Interface, assigner un responsable sur plusieurs recrutements d'un organisme ([#1438](https://github.com/betagouv/csplab/pull/1438))
- Supprimer un membre de l'équipe de recrutement ([#1445](https://github.com/betagouv/csplab/pull/1445))
- Ajoute l'enum Radius ([#1449](https://github.com/betagouv/csplab/pull/1449))
- Motifs refus candidature ([#1430](https://github.com/betagouv/csplab/pull/1430))
- Interface, enregistrer le motif de refus d'une ou plusieurs candidatures ([#1431](https://github.com/betagouv/csplab/pull/1431))
- Persister le motif de refus d'une ou plusieurs candidatures en db ([#1432](https://github.com/betagouv/csplab/pull/1432))
- Enregistre le nom et le prénom issus de ProConnect ([#1451](https://github.com/betagouv/csplab/pull/1451))
- Back, assigner un responsable sur plusieurs recrutements d'un organisme ([#1452](https://github.com/betagouv/csplab/pull/1452))
- Add document model, its FileField wire to S3 storage and its enum ([#1473](https://github.com/betagouv/csplab/pull/1473))
- Assigner un responsable recrutement en lot ([#1483](https://github.com/betagouv/csplab/pull/1483))
- Ajoute CspSearchBar et l'utilise pour toutes les recherches ([#1491](https://github.com/betagouv/csplab/pull/1491))
- Ouvre le panneau de candidature depuis le kanban ([#1477](https://github.com/betagouv/csplab/pull/1477))
- Ajoute les onglets et la colonne de droite au panneau de candidature ([#1487](https://github.com/betagouv/csplab/pull/1487))
- Navigue entre les candidatures de l'étape depuis le panneau ([#1489](https://github.com/betagouv/csplab/pull/1489))
- Attacher un agent à l'organisme lors de son ajout dans un recrutement ([#1501](https://github.com/betagouv/csplab/pull/1501))
- Change l'étape d'une candidature depuis le panneau ([#1493](https://github.com/betagouv/csplab/pull/1493))
- Uniformise l'ajout d'une personne ([#1505](https://github.com/betagouv/csplab/pull/1505))
- Retrouve le SIRET DILA manquant via une API externe ([#1482](https://github.com/betagouv/csplab/pull/1482))
- Prépare l'import des organisations Talentsoft ([#1499](https://github.com/betagouv/csplab/pull/1499))
- Ajoute TalentsoftOrganisme et l'endpoint creer_modifier ([#1502](https://github.com/betagouv/csplab/pull/1502))
- Setup candidature logs view interface ([#1459](https://github.com/betagouv/csplab/pull/1459))
- Affiche un message d'état vide si pas de recrutements ([#1514](https://github.com/betagouv/csplab/pull/1514))
- Interface du endpoint de la vue de detail d'une candidature ([#1462](https://github.com/betagouv/csplab/pull/1462))
- Visualiser un document en tant qu'agent autorisé ([#1475](https://github.com/betagouv/csplab/pull/1475))
- Publie les organismes Talentsoft préparés vers web ([#1516](https://github.com/betagouv/csplab/pull/1516))
- Rend organisme_id optionnel pour l'upsert des organismes Talentsoft ([#1515](https://github.com/betagouv/csplab/pull/1515))
- Gestion des permissions sur les Notes ([#1507](https://github.com/betagouv/csplab/pull/1507))
- Ajoute le code entité DGAFP Talentsoft sur les offres ([#1546](https://github.com/betagouv/csplab/pull/1546))
- Remonte le code entité DGAFP Talentsoft vers web ([#1547](https://github.com/betagouv/csplab/pull/1547))
- Demande un motif avant de refuser une candidature ([#1506](https://github.com/betagouv/csplab/pull/1506))
- Alimenter le detail d'une candidature avec les données réelles ([#1550](https://github.com/betagouv/csplab/pull/1550))
- Interface de liste des conversations d'une candidature  ([#1536](https://github.com/betagouv/csplab/pull/1536))
- Interface de detail des messages d'une conversation ([#1537](https://github.com/betagouv/csplab/pull/1537))
- Ajoute le référentiel des organismes Talentsoft à l'API fake-ts ([#1554](https://github.com/betagouv/csplab/pull/1554))
- Lister les document d'une candidature en tant qu'agent autorisé ([#1476](https://github.com/betagouv/csplab/pull/1476))
- Affiche le CV et les documents dans le panneau de candidature ([#1549](https://github.com/betagouv/csplab/pull/1549))
- Affiche la liste des conversations d'une candidature ([#1563](https://github.com/betagouv/csplab/pull/1563))
- Alimente le panneau par le détail de la candidature ([#1556](https://github.com/betagouv/csplab/pull/1556))
- Ajoute une note sur la candidature depuis le panneau ([#1562](https://github.com/betagouv/csplab/pull/1562))
- Affiche les messages d'un conversation ([#1564](https://github.com/betagouv/csplab/pull/1564))
- Harmonise la sidebar, l'en-tête de page et la largeur des pages ([#1575](https://github.com/betagouv/csplab/pull/1575))
- Interface de creation d'une conversation ([#1561](https://github.com/betagouv/csplab/pull/1561))
- Interface de reponse à une conversation ([#1585](https://github.com/betagouv/csplab/pull/1585))
- Améliore les messages d'état recrutements ([#1589](https://github.com/betagouv/csplab/pull/1589))
- Expose l'organisation Talentsoft dans le détail d'une offre ([#1565](https://github.com/betagouv/csplab/pull/1565))
- Ajoute l'endpoint fake-ts de détail d'une organisation ([#1566](https://github.com/betagouv/csplab/pull/1566))
- Filtre les offres par organisme Talentsoft et ses descendants ([#1568](https://github.com/betagouv/csplab/pull/1568))
- Intègre le garde-fou de saisie non enregistrée au panneau ([#1594](https://github.com/betagouv/csplab/pull/1594))
- Annonce la mise en pause du produit CV sur la page d'accueil ([#1587](https://github.com/betagouv/csplab/pull/1587))
- Trace la consultation des membres d'un organisme ([#1598](https://github.com/betagouv/csplab/pull/1598))
- Transcode le code entité des organisations Talentsoft ARS ([#1615](https://github.com/betagouv/csplab/pull/1615))
- Trace l'initialisation des étapes d'un organisme ([#1626](https://github.com/betagouv/csplab/pull/1626))

### <!-- 2 --> Modified

- Reecriture des services de lecture/écriture des services de Notes ([#1494](https://github.com/betagouv/csplab/pull/1494))
- Renommage des services Notes et mise à jour des routes ([#1495](https://github.com/betagouv/csplab/pull/1495))
- Transforme le panneau candidature en modale ([#1569](https://github.com/betagouv/csplab/pull/1569))
- Ajout de candidature agent service ([#1570](https://github.com/betagouv/csplab/pull/1570))
- Place l'espacement des boutons dans le pied des fenêtres et des tiroirs ([#1596](https://github.com/betagouv/csplab/pull/1596))

### <!-- 4 --> Fixed

- Répare la tâche mise web:emulate-prod ([#1457](https://github.com/betagouv/csplab/pull/1457))
- Augmente le nombre de bases redis pour pytest-xdist ([#1448](https://github.com/betagouv/csplab/pull/1448))
- Remove "vous n'avez pas de compte" link ([#1454](https://github.com/betagouv/csplab/pull/1454))
- Enregistre et recherche les emails en minuscules ([#1471](https://github.com/betagouv/csplab/pull/1471))
- Corrige le mot de passe des comptes du seed ([#1465](https://github.com/betagouv/csplab/pull/1465))
- Affiche seulement les responsables actifs dans le tableau des recrutements ([#1484](https://github.com/betagouv/csplab/pull/1484))
- Annonce le bouton de fermeture des tiroirs et modales en français ([#1492](https://github.com/betagouv/csplab/pull/1492))
- Garde les métiers en tests, inferieurs aux limites de taille des Labels ([#1544](https://github.com/betagouv/csplab/pull/1544))
- Conserve les établissements FINESS autonomes sans rattachement ([#1542](https://github.com/betagouv/csplab/pull/1542))
- Ne conserve que les établissements FINESS publics ([#1551](https://github.com/betagouv/csplab/pull/1551))
- Corrige le test flaky de mise à jour des étapes de recrutement ([#1552](https://github.com/betagouv/csplab/pull/1552))
- Stocke le code et le code parent Talentsoft des organismes en entiers ([#1553](https://github.com/betagouv/csplab/pull/1553))
- Ne conserve que les établissements FINESS publics de santé et médico-sociaux ([#1595](https://github.com/betagouv/csplab/pull/1595))
- Retrouve les offres par référence et source à l'upsert ([#1576](https://github.com/betagouv/csplab/pull/1576))
- Ignore le niveau de diplôme « Non renseigné » de l'ARS ([#1616](https://github.com/betagouv/csplab/pull/1616))
- Normalise les corps d'erreur des endpoints internes ([#1456](https://github.com/betagouv/csplab/pull/1456))

## [0.2.0] - 2026-09-15

### <!-- 0 --> Breaking Changes

- ✨(ingestion) fetch secrets from Scaleway Secret Manager ([#1280](https://github.com/betagouv/csplab/pull/1280))
- ✨(ocr) fetch secrets from Scaleway Secret Manager ([#1301](https://github.com/betagouv/csplab/pull/1301))
- ✨(web) fetch secrets from Scaleway Secret Manager ([#1302](https://github.com/betagouv/csplab/pull/1302))
- ♻️(web) move the frontend to src/web/frontend ([#1344](https://github.com/betagouv/csplab/pull/1344))
- ♻️(web) merge the frontend package into csplab-web ([#1346](https://github.com/betagouv/csplab/pull/1346))
- 🔥(candidate) Désactivation du parcours candidat ([#1404](https://github.com/betagouv/csplab/pull/1404))

### <!-- 1 --> Added

- ✨(recruteur) Ajout du usecase d'ajout d'un membre dans un organisme ([#1264](https://github.com/betagouv/csplab/pull/1264))
- ✨(recruteur) Ajout du usecase de mise à jour du rôle d'un membre dans un organisme ([#1269](https://github.com/betagouv/csplab/pull/1269))
- ✨(recruteur) Ajout du usecase de revocation du rôle d'un membre dans un organisme ([#1273](https://github.com/betagouv/csplab/pull/1273))
- ✨(recruteur) update step config in recruitment ([#1259](https://github.com/betagouv/csplab/pull/1259))
- ✨(identite) create organisme ([#1283](https://github.com/betagouv/csplab/pull/1283))
- ✨(recruteur) get recruitment steps ([#1274](https://github.com/betagouv/csplab/pull/1274))
- ✨(ingestion) ajoute le référentiel GIPCDG pour l'import des organismes ([#1224](https://github.com/betagouv/csplab/pull/1224))
- ✨(recruteur) update organisme ([#1290](https://github.com/betagouv/csplab/pull/1290))
- ✨(recruteur) get organismes list ([#1291](https://github.com/betagouv/csplab/pull/1291))
- ✨(ingestion) importe les organismes de la DILA pour le versant FPE ([#1262](https://github.com/betagouv/csplab/pull/1262))
- ✨(web-ingestion) add organismes/creer_modifier upsert endpoint ([#1249](https://github.com/betagouv/csplab/pull/1249))
- ✨(recruteur) implement interface organisme detail ([#1255](https://github.com/betagouv/csplab/pull/1255))
- ⚡️(recruteur) add AuditLogWriter log action calls to the organisme member attach/update/revoke usecases ([#1309](https://github.com/betagouv/csplab/pull/1309))
- ✨(ingestion) expose les endpoints fake-ts dans le schéma OpenAPI et Redoc ([#1306](https://github.com/betagouv/csplab/pull/1306))
- ✨(recruteur) implement usecase organisme detail  ([#1256](https://github.com/betagouv/csplab/pull/1256))
- ✨(ats-presentation) wire organisme detail endpoint ([#1279](https://github.com/betagouv/csplab/pull/1279))
- ♻️(ingestion) utilise datetime pour date_creation et date_derniere_activite des organismes ([#1311](https://github.com/betagouv/csplab/pull/1311))
- ✨(ingestion) cibler un référentiel pour le pipeline organismes et ajoute un bin ([#1310](https://github.com/betagouv/csplab/pull/1310))
- ✨(ats-presentation) add a member to an organisme ([#1316](https://github.com/betagouv/csplab/pull/1316))
- ✨(infrastructure) update seeds ([#1315](https://github.com/betagouv/csplab/pull/1315))
- ✨(presentation) navigation by roles ([#1321](https://github.com/betagouv/csplab/pull/1321))
- ✨(recruteur) endpoint de creation d'un agent ([#1318](https://github.com/betagouv/csplab/pull/1318))
- ✨(recruteur) endpoint de recherche d'un agent à partir de son email ([#1322](https://github.com/betagouv/csplab/pull/1322))
- 📝(docs) propose moving the frontend out of the presentation layer (ADR 010) ([#1341](https://github.com/betagouv/csplab/pull/1341))
- ✨(presentation) switch organisme ([#1339](https://github.com/betagouv/csplab/pull/1339))
- ✨(infrastructure) add seeds for organisms switch ([#1377](https://github.com/betagouv/csplab/pull/1377))
- ✨(ingestion) expose les référentiels fake-ts via /referentials/{type} ([#1379](https://github.com/betagouv/csplab/pull/1379))
- ✨(recruteur) Affichage des membres d'un recrutement - back + interface ([#1383](https://github.com/betagouv/csplab/pull/1383))
- ♻️(web) génère les 2 schémas OpenAPI dans web:schema ([#1388](https://github.com/betagouv/csplab/pull/1388))
- ✨(recruteur) search and attach a known member ([#1391](https://github.com/betagouv/csplab/pull/1391))
- ✨(recruteur) create and add user to organisme ([#1395](https://github.com/betagouv/csplab/pull/1395))
- 🔧(tooling) generate ts related internal schema when running web:schema ([#1398](https://github.com/betagouv/csplab/pull/1398))
- ✨(ingestion) ajoute les référentiels ARS extraits du tableur ([#1399](https://github.com/betagouv/csplab/pull/1399))
- ✨(recruteur-interface) Ajouter un agent à l'équipe de recrutement ([#1385](https://github.com/betagouv/csplab/pull/1385))
- ✨(recruteur-interface) modifier le rôle d'un agent dans l'équipe de recrutement ([#1389](https://github.com/betagouv/csplab/pull/1389))
- ✨(recruteur-interface) revoke agent's role on a recrutement ([#1392](https://github.com/betagouv/csplab/pull/1392))
- ✨(ingestion) transcode les codes TalentSoft par Source via des tables CSV ([#1403](https://github.com/betagouv/csplab/pull/1403))
- 📝(doc) document env var and Scaleway secrets management ([#1410](https://github.com/betagouv/csplab/pull/1410))
- ✨(ingestion) mappe les spécialisations TalentSoft vers criteres.specialisations ([#1411](https://github.com/betagouv/csplab/pull/1411))
- ♻️(ingestion) dérive REQUIRED_TABLES des appels transcoder.translate ([#1414](https://github.com/betagouv/csplab/pull/1414))
- ♻️(tooling) mutualiser le backup DB Scaleway entre web et ingestion ([#1407](https://github.com/betagouv/csplab/pull/1407))
- ✨(recruteur-back) Ajouter un agent à l'équipe de recrutement ([#1409](https://github.com/betagouv/csplab/pull/1409))
- ✨(recruteur-back) Modifier le role d'un agent dans l'équipe de recrutement ([#1412](https://github.com/betagouv/csplab/pull/1412))
- ✨(recruteur-back) Revoquer le role d'un agent dans l'équipe de recrutement ([#1416](https://github.com/betagouv/csplab/pull/1416))
- ✨(ats) Affiche le tableau des membres d'un recrutement ([#1420](https://github.com/betagouv/csplab/pull/1420))
- ♻️(recruteur) mutualisation de la gestion du rôle d'un agent dans un recrutement ([#1419](https://github.com/betagouv/csplab/pull/1419))
- Ajoute un membre à l'équipe de recrutement ([#1437](https://github.com/betagouv/csplab/pull/1437))
- Ajoute le temps de travail dans OffersCleaner ([#1436](https://github.com/betagouv/csplab/pull/1436))
- Ajoute la suppression des organismes ([#1386](https://github.com/betagouv/csplab/pull/1386))

### <!-- 2 --> Modified

- ✨(ats-presentation) improve tab management and behaviour ([#1293](https://github.com/betagouv/csplab/pull/1293))
- ♻️(ats-presentation) setup automatic icon registry ([#1294](https://github.com/betagouv/csplab/pull/1294))
- 💎(ats-presentation) improve table based pages styling ([#1292](https://github.com/betagouv/csplab/pull/1292))
- 🎨(recruteur) raise error loudly when agent_id not found ([#1312](https://github.com/betagouv/csplab/pull/1312))
- ♻️(tooling) inject scaleway secrets from the mise env ([#1317](https://github.com/betagouv/csplab/pull/1317))
- ♻️(referentiel) convertir les enums en TextChoices Django like ([#1314](https://github.com/betagouv/csplab/pull/1314))
- 💎(ats-presentation) tab icons, toolbar and segmented control on the candidatures views ([#1331](https://github.com/betagouv/csplab/pull/1331))
- 🔧(tooling) mise config and drop direnv ([#1332](https://github.com/betagouv/csplab/pull/1332))
- 🐛(web-test) fix jsonschema RefResolver deprecation ([#1342](https://github.com/betagouv/csplab/pull/1342))
- ✨(recruteur) reattach revoked agent to an organisme ([#1343](https://github.com/betagouv/csplab/pull/1343))
- ✨(presentation) Refactor routing to be organisme-scoped ([#1338](https://github.com/betagouv/csplab/pull/1338))
- 🔧(tooling) let a dev proxy set hosts and ports ([#1354](https://github.com/betagouv/csplab/pull/1354))
- ♻️(commons) ADR-009 : ajout de factory boy et application au contexte commons ([#1362](https://github.com/betagouv/csplab/pull/1362))
- ♻️(commons) ADR-009 : factory application au contexte ingestion ([#1363](https://github.com/betagouv/csplab/pull/1363))
- ♻️(commons) ADR-009 : factory application au contexte referentiel ([#1364](https://github.com/betagouv/csplab/pull/1364))
- ♻️(commons) ADR-009 : factory application au contexte identite ([#1365](https://github.com/betagouv/csplab/pull/1365))
- ♻️(recruteur) replace RecrutementFactory.create_model with RecrutementDjangoFactory in tests ([#1366](https://github.com/betagouv/csplab/pull/1366))
- ♻️(commons) ADR-009 : factory application au contexte candidature ([#1371](https://github.com/betagouv/csplab/pull/1371))
- ♻️(api) factorise les headers X-RateLimit-* en components OpenAPI ([#1387](https://github.com/betagouv/csplab/pull/1387))
- ✨(recruteur) drop agent identity fields ([#1393](https://github.com/betagouv/csplab/pull/1393))
- ♻️(tooling) reuse the front types task in web:schema ([#1401](https://github.com/betagouv/csplab/pull/1401))
- ♻️(recruteur) ADR-009, utiliser les factory Django dans le seed recruteur ([#1400](https://github.com/betagouv/csplab/pull/1400))
- ♻️(presentation) ADR-009: securiser la suite de test  ([#1396](https://github.com/betagouv/csplab/pull/1396))
- Migre vers Conventional Commits ([#1415](https://github.com/betagouv/csplab/pull/1415))
- Adaptation du service de gestion des permissions ADR-009 ([#1427](https://github.com/betagouv/csplab/pull/1427))
- Renommage des rôles dans l'organisme ([#1428](https://github.com/betagouv/csplab/pull/1428))
- ✨(identite) redirect user to the login page after logout ([#1384](https://github.com/betagouv/csplab/pull/1384))

### <!-- 4 --> Fixed

- 🐛(ingestion) fix test_schema_path_visibility ([#1355](https://github.com/betagouv/csplab/pull/1355))
- ⚡️(ingestion) reduce peak memory in the organismes pipeline ([#1369](https://github.com/betagouv/csplab/pull/1369))
- 🐛(ingestion) met à jour upsert_at lors de la publication des organismes ([#1370](https://github.com/betagouv/csplab/pull/1370))
- 🐛(ingestion) injecte l'env Scaleway dans les jobs cron ([#1378](https://github.com/betagouv/csplab/pull/1378))
- 🐛(tooling) corrige le listing vide des secrets Scaleway ([#1397](https://github.com/betagouv/csplab/pull/1397))
- 🔧(tooling) set factory-boy as default deps, not dev deps ([#1417](https://github.com/betagouv/csplab/pull/1417))
- Corrige le déploiement Scalingo du backup DB ([#1434](https://github.com/betagouv/csplab/pull/1434))
- Corrige le regex du hook commit-msg pour la portabilité ([#1435](https://github.com/betagouv/csplab/pull/1435))

## [0.1.16] - 2026-09-01

### <!-- 0 --> Breaking Changes

- ✨(recruteur-presentation) add create organisme view ([#1178](https://github.com/betagouv/csplab/pull/1178))
- ✨(tooling) run every task natively with mise ([#1276](https://github.com/betagouv/csplab/pull/1276))

### <!-- 1 --> Added

- ✨(ats-presentation) wire etape candidature patch from frontend ([#1197](https://github.com/betagouv/csplab/pull/1197))
- ⚡️(ci) cache Playwright browsers between runs ([#1202](https://github.com/betagouv/csplab/pull/1202))
- ✨(ats-presentation) add a combobox base component ([#1198](https://github.com/betagouv/csplab/pull/1198))
- ✨(ingestion) import et nettoyage d'établissements FINESS ([#1190](https://github.com/betagouv/csplab/pull/1190))
- ✨(ingestion) complète le référentiel des catégories d'entité géographique ([#1209](https://github.com/betagouv/csplab/pull/1209))
- ✨(identite) INTERFACE : ajouter la liste des organismes de rattachement d'un utilisateur agent ([#1213](https://github.com/betagouv/csplab/pull/1213))
- ✨(recruteur) INTERFACE : obtenir la liste des agents d'un organisme ([#1216](https://github.com/betagouv/csplab/pull/1216))
- ✨(recruteur) INTERFACE : ajouter un rôle pour un agent dans un organisme ([#1219](https://github.com/betagouv/csplab/pull/1219))
- ✨(recruteur) INTERFACE : modïfier un agent dans un organisme ([#1222](https://github.com/betagouv/csplab/pull/1222))
- ✨(recruteur) INTERFACE : révoquer un agent d'un organisme ([#1223](https://github.com/betagouv/csplab/pull/1223))
- ✨(ingestion) publie les organismes nettoyés et CRON hebdomadaire ([#1212](https://github.com/betagouv/csplab/pull/1212))
- ✨(ats-presentation) wire user current organisme ([#1225](https://github.com/betagouv/csplab/pull/1225))
- ✅(ats-presentation) add e2e harness for the ats spa ([#1196](https://github.com/betagouv/csplab/pull/1196))
- ✨(ats-presentation) add organismes admin list ([#1207](https://github.com/betagouv/csplab/pull/1207))
- ✨(ats-presentation) add organisme creation from the admin list ([#1228](https://github.com/betagouv/csplab/pull/1228))
- ✨(ats-presentation) allow editing an organisme from the admin list ([#1229](https://github.com/betagouv/csplab/pull/1229))
- ✨(ats-presentation) add organisme detail page ([#1208](https://github.com/betagouv/csplab/pull/1208))
- ✨(recruteur) init etapes recrutement ([#1204](https://github.com/betagouv/csplab/pull/1204))
- ✨(ats-presentation) add the organismes member management tab ([#1254](https://github.com/betagouv/csplab/pull/1254))
- 🐛(ingestion) ne garder qu'une seule structure FINESS par SIRET ([#1258](https://github.com/betagouv/csplab/pull/1258))
- 🚧(identite) proconnect authent ([#1072](https://github.com/betagouv/csplab/pull/1072))
- ✨(recruteur) Ajout du usecase de liste des agents d'un organisme ([#1240](https://github.com/betagouv/csplab/pull/1240))

### <!-- 2 --> Modified

- ♻️(identite-infrastructure) convertit `username` en UUIDField ([#1200](https://github.com/betagouv/csplab/pull/1200))
- ♻️(identite-infrastructure) simplifier la déclaration des clés étrangères sur Agent et Candidat ([#1201](https://github.com/betagouv/csplab/pull/1201))
- ♻️(recruteur-presentation) add versant and counts in get_organismes ([#1221](https://github.com/betagouv/csplab/pull/1221))
- ♻️(identite) renommage des variables et méthodes liées aux utilisateurs : `entity_id` devient `username` ([#1226](https://github.com/betagouv/csplab/pull/1226))
- ✨(identite-usecase) alimenter les roles de l'agent dans le endpoint identite:users-detail avec les données du repo ([#1232](https://github.com/betagouv/csplab/pull/1232))
- ♻️(recruteur-presentation) convert update_agent_role from PATH to PUT method ([#1234](https://github.com/betagouv/csplab/pull/1234))
- 🎨(web) fix usecase classes name to apply to camel case rule : ListNotesUsecase becomes list_notes_usecase ([#1235](https://github.com/betagouv/csplab/pull/1235))
- ♻️(ingestion) uniformise le nom des usecase (UseCase > Usecase) ([#1238](https://github.com/betagouv/csplab/pull/1238))
- ♻️(identite) Intégrer la gestion des membres d'un organisme dans OrganismePermissionService (partie 1 : refacto) ([#1239](https://github.com/betagouv/csplab/pull/1239))
- ♻️(tooling) Centralize Node.js and pnpm version definitions ([#1244](https://github.com/betagouv/csplab/pull/1244))
- 🔧(tooling) do not exit on first failure when running the whole back test suite in parallelized mode ([#1261](https://github.com/betagouv/csplab/pull/1261))
- 🎨(repo) correction de la casse des méthodes IUsecase et IAsyncUsecase ([#1243](https://github.com/betagouv/csplab/pull/1243))
- 🔧(tooling) modify commitizen schema_pattern for subjects ([#1268](https://github.com/betagouv/csplab/pull/1268))
- 🔧(tooling) add native mise tasks for front checks and e2e ([#1242](https://github.com/betagouv/csplab/pull/1242))
- ♻️(ci) use mise in web ci workflow ([#1284](https://github.com/betagouv/csplab/pull/1284))
- ♻️(ci) use mise in ingestion ci workflow ([#1285](https://github.com/betagouv/csplab/pull/1285))
- ♻️(ci) use mise in ocr ci workflow ([#1287](https://github.com/betagouv/csplab/pull/1287))

### <!-- 3 --> Removed

- 🔥(ingestion) supprime l'import et l'archivage des offres via l'API Talentsoft ([#1217](https://github.com/betagouv/csplab/pull/1217))
- 🔥(recruteur-presentation) delete endpoint get organisme recruteur details ([#1218](https://github.com/betagouv/csplab/pull/1218))

### <!-- 4 --> Fixed

- 🐛(ats-presentation) surface front-end errors in dev ([#1230](https://github.com/betagouv/csplab/pull/1230))
- 🐛(ingestion) convert Lambert-93 coordinates from FINESS to WGS84 ([#1245](https://github.com/betagouv/csplab/pull/1245))
- 🐛(ingestion) ne garder que les EGE FINESS actifs et porteurs ([#1252](https://github.com/betagouv/csplab/pull/1252))
- 🔒️(ci) empêcher l'injection de script via titre de PR et nom de branche ([#1253](https://github.com/betagouv/csplab/pull/1253))
- 🔧(tooling) add failure diagnostics for the e2e suite so the next flake in test_smoke.py will be diagnosable ([#1265](https://github.com/betagouv/csplab/pull/1265))

## [0.1.15] - 2026-08-18

### <!-- 1 --> Added

- ✨(api) utiliser Redis comme backend de cache pour le throttling ([#1086](https://github.com/betagouv/csplab/pull/1086))
- ✨(api) valider domaine et metier RMFP sur ProfessionInputSerializer ([#1089](https://github.com/betagouv/csplab/pull/1089))
- ✨(ats-recrutement) Modification des étapes de recrutement au niveau d'une offre ([#1088](https://github.com/betagouv/csplab/pull/1088))
- ✨(api) filtrer OfferSummariesView par region, department et country ([#1091](https://github.com/betagouv/csplab/pull/1091))
- ✨(api) valider pays alpha-3 et bornes lat/long sur LocalisationSerializer ([#1090](https://github.com/betagouv/csplab/pull/1090))
- ✨(api) filtrer OffersListView par région, département et pays ([#1092](https://github.com/betagouv/csplab/pull/1092))
- ✨(api) amélioration de la navigation ([#1094](https://github.com/betagouv/csplab/pull/1094))
- ✨(ingestion) ajouter le référentiel RMFPv2 au payload metier ([#1095](https://github.com/betagouv/csplab/pull/1095))
- 🐛(ingestion) ignorer le préfixe ER pour calculer le domaine RMFPv2 ([#1096](https://github.com/betagouv/csplab/pull/1096))
- ✨(ingestion) filtrer OfferSummariesView par latitude, longitude et rayon ([#1097](https://github.com/betagouv/csplab/pull/1097))
- ✨(api) filtrer OffersListView par latitude, longitude et rayon ([#1098](https://github.com/betagouv/csplab/pull/1098))
- ✨(api) ajouter les filtres domain, organization et publicationDate sur OfferSummariesView ([#1099](https://github.com/betagouv/csplab/pull/1099))
- ✨(api) ajouter les filtres domaine, organisme et date_publication sur OffersListView ([#1100](https://github.com/betagouv/csplab/pull/1100))
- ✨(ats-recrutements) Clarification comportement drawer et modale traitement par lot ([#1105](https://github.com/betagouv/csplab/pull/1105))
- ✨(ats-recrutements) add autoscroll to kanban for better ux ([#1107](https://github.com/betagouv/csplab/pull/1107))
- ✨(api) filtrer OfferSummariesView par mots-clés (recherche plein texte) ([#1110](https://github.com/betagouv/csplab/pull/1110))
- ✨(api) filtrer OffersListView par mots-clés (recherche plein texte) ([#1125](https://github.com/betagouv/csplab/pull/1125))
- ✨(api) traduire les codes legacy et détecter le type dans locations= sur OfferSummariesView ([#1126](https://github.com/betagouv/csplab/pull/1126))
- ✨(api) filtrer OfferSummariesView par zone géographique (area) ([#1134](https://github.com/betagouv/csplab/pull/1134))
- ✨(api) filtrer OffersListView par zone géographique (area) ([#1136](https://github.com/betagouv/csplab/pull/1136))
- ✨(recruteur-application) implement changer_etape_candidatures_usecase  ([#1138](https://github.com/betagouv/csplab/pull/1138))
- ✨(api) ajouter l'endpoint /api/fake-ts/offers/getoffer ([#1153](https://github.com/betagouv/csplab/pull/1153))
- ✨(recruteur-infrastructure) implement changer_etape_candidatures_usecase ([#1154](https://github.com/betagouv/csplab/pull/1154))
- ✨(candidature) different updated dates by recruteur and candidate([#1156](https://github.com/betagouv/csplab/pull/1156))
- ✨(identite) ajout de colonnes à Organisme ([#1182](https://github.com/betagouv/csplab/pull/1182))

### <!-- 2 --> Modified

- ✨(recrutements) Endpoint dédié pour le détail d'un recrutement ([#1101](https://github.com/betagouv/csplab/pull/1101))
- ♻️(ats-recrutements) Séparer les filtres des tableaux mes recrutements ([#1103](https://github.com/betagouv/csplab/pull/1103))
- ♻️(candidature) clean candidature bounded context ([#1155](https://github.com/betagouv/csplab/pull/1155))
- ♻️(recruteur-application) move NoteReadModel and INoteQueryService to application ([#989](https://github.com/betagouv/csplab/pull/989))

### <!-- 3 --> Removed

- ♻️(ats-recrutements) Remove kindcontrat filter ([#1084](https://github.com/betagouv/csplab/pull/1084))

### <!-- 4 --> Fixed

- Correct CspDialog content placement ([#1093](https://github.com/betagouv/csplab/pull/1093))
- ✨(ats-recrutements) Fix overflow x kanban ([#1102](https://github.com/betagouv/csplab/pull/1102))
- 🐛(ats-recrutements) Corriger la largeur des searchbar ([#1104](https://github.com/betagouv/csplab/pull/1104))

## [0.1.14] - 2026-08-04

### <!-- 0 --> Breaking Changes

- ✨(recruteur) infra et presentation mes recrutements ([#963](https://github.com/betagouv/csplab/pull/963))
- 🔥(ingestion) supprimer la forme de contrat STAGE ([#998](https://github.com/betagouv/csplab/pull/998))

### <!-- 1 --> Added

- ✨(frontend) integration du kanban et ajout du switch liste ([#947](https://github.com/betagouv/csplab/pull/947))
- ✨(ats-presentation) add search and filters to candidatures views ([#977](https://github.com/betagouv/csplab/pull/977))
- ♻️(recruteur-usecase) mes recrutements ([#945](https://github.com/betagouv/csplab/pull/945))
- ⚡️(ingestion-presentation) update last_login when user request his.her jwt token ([#982](https://github.com/betagouv/csplab/pull/982))
- ✨(ingestion) add fin_candidature, debut_vacance_poste to offert upsert payload ([#970](https://github.com/betagouv/csplab/pull/970))
- ✨(ingestion) transmettre les coordonnées GPS des offres vers l'API web ([#969](https://github.com/betagouv/csplab/pull/969))
- ✨(ats-presentation) keep candidatures page stable while loading ([#980](https://github.com/betagouv/csplab/pull/980))
- 🔧(ats-presentation) setup pinia colada (plugin, devtools, sentry) ([#979](https://github.com/betagouv/csplab/pull/979))
- ✨(ats-presentation) add dedicated component skeletons ([#981](https://github.com/betagouv/csplab/pull/981))
- ✨(recruteur-domain) mise en place des modèles de rôles agents ([#1000](https://github.com/betagouv/csplab/pull/1000))
- ✨(frontend) Traitement par lot candidatures changement étape ([#948](https://github.com/betagouv/csplab/pull/948))
- 🐛(ingestion) accepter modificationDate null avec fallback sur le timestamp courant ([#1019](https://github.com/betagouv/csplab/pull/1019))
- ✨(recruteur-rbac) Mise en place du RBAC sur les organismes recruteurs ([#1002](https://github.com/betagouv/csplab/pull/1002))
- ✨(recruteur-rbac) setup organisme authorization on lister_mes_recrutements ([#1020](https://github.com/betagouv/csplab/pull/1020))
- 🐛(ingestion) gérer les codes NIV_DIPL dans le mapping du niveau d'études ([#1028](https://github.com/betagouv/csplab/pull/1028))
- ✨(identite-domain) Mise en place du RBAC sur la creation d'un organisme ([#1025](https://github.com/betagouv/csplab/pull/1025))
- ✨(recrutement-application) Mise en place RBAC agent pour la liste des recrutements ([#1026](https://github.com/betagouv/csplab/pull/1026))
- ✨(recrutement-application) Mise en place RBAC agent pour les vues de detail d'un recrutement ([#1030](https://github.com/betagouv/csplab/pull/1030))
- ♻️(recruteur-presentation) add logout and refactor user store to pinia colada ([#1022](https://github.com/betagouv/csplab/pull/1022))
- ♻️(ats-presentation) add page container width rules and async components ([#1036](https://github.com/betagouv/csplab/pull/1036))
- 🔧(tooling) add mise tasks as an ergonomic layer over make ([#1043](https://github.com/betagouv/csplab/pull/1043))
- 🐛(ingestion) gérer les codes expérience 3ansouplus et 6ansouplus ([#1046](https://github.com/betagouv/csplab/pull/1046))
- ✨(ingestion) add ARS-specific contract type mapping ([#1047](https://github.com/betagouv/csplab/pull/1047))
- 🚧(recrutement-presentation) changer etape recrutement endpoint - INTERFACE ([#1035](https://github.com/betagouv/csplab/pull/1035))
- ✨(recruteur-usecase) Mise en place RBAC pour les agents selon leurs rôles sur un recrutement ([#1054](https://github.com/betagouv/csplab/pull/1054))
- 🔥(ci) supprimer le script de rebase automatique après approbation de PR ([#1059](https://github.com/betagouv/csplab/pull/1059))
- ✨(api) ajouter une limite quotidienne au débit de l'API key ([#1061](https://github.com/betagouv/csplab/pull/1061))
- ✨(recruteur-usecase) Pipeline Offre - consultation et mise à jour - INTERFACE ([#1048](https://github.com/betagouv/csplab/pull/1048))
- ✨(recruteur-usecase) Pipeline Offre - reinitialisation des étapes - INTERFACE ([#1050](https://github.com/betagouv/csplab/pull/1050))
- ✨(ingestion) mapper MENJ vers le versant FPE ([#1065](https://github.com/betagouv/csplab/pull/1065))
- ✨(api) ajouter les en-têtes X-RateLimit-Limit/Remaining/Reset aux réponses ([#1068](https://github.com/betagouv/csplab/pull/1068))
- ♻️(recrutement-presentation) mise en place RBAC pour la mise à jour du pipeline d'une offre ([#1069](https://github.com/betagouv/csplab/pull/1069))
- ✨(api) ajouter l'endpoint /api/fake-ts/offersummaries au format Talentsoft ([#1071](https://github.com/betagouv/csplab/pull/1071))
- ✨(ingestion) ajouter working_place et management sur les offres Talentsoft ([#1076](https://github.com/betagouv/csplab/pull/1076))
- ✨(api) ajouter des filtres category/verse/contractType/experienceLevel à /api/fake-ts/offersummaries ([#1075](https://github.com/betagouv/csplab/pull/1075))
- ✨(api) ajouter des filtres category/verse/contractType/experienceLevel à /api/v1/offres ([#1077](https://github.com/betagouv/csplab/pull/1077))
- ✨(api) ajouter des filtres management/workingPlace à OfferSummariesQuerySerializer ([#1078](https://github.com/betagouv/csplab/pull/1078))
- ✨(api) ajouter des filtres management/lieu_de_travail à OffersListView ([#1079](https://github.com/betagouv/csplab/pull/1079))
- ♻️(api) renommer le paramètre domain en domaine sur ListMetiersFiltersSerializer ([#1080](https://github.com/betagouv/csplab/pull/1080))
- ✨(api) ajouter le référentiel métier RMFPv2 sur les offres ([#1081](https://github.com/betagouv/csplab/pull/1081))
- ✨(api) ajouter le champ code_emploi_local sur les offres ([#1082](https://github.com/betagouv/csplab/pull/1082))
- ✨(api) ajouter le champ functional_area_code sur les offres ([#1083](https://github.com/betagouv/csplab/pull/1083))

### <!-- 2 --> Modified

- ♻️(ats-presentation) harmonise shared pages shell ([#978](https://github.com/betagouv/csplab/pull/978))
- 🔥(infrastructure) refactoriser quertsetpage with mappers ([#976](https://github.com/betagouv/csplab/pull/976))
- 🎨(web-presentation) get better loggers name ([#986](https://github.com/betagouv/csplab/pull/986))
- 🐛(referentiel) remplacer temps partiel par Temps incomplet ([#999](https://github.com/betagouv/csplab/pull/999))
- ♻️(ats-presentation) migrate recrutements lists to pinia colada queries ([#1003](https://github.com/betagouv/csplab/pull/1003))
- ⚡️(ingestion-presentation) remove browsable api rendered option in DRF ([#1004](https://github.com/betagouv/csplab/pull/1004))
- ♻️(ats-presentation) migrate candidatures data to shared colada query ([#983](https://github.com/betagouv/csplab/pull/983))
- ♻️(ats-presentation) migrate etapes recrutement to colada mutations ([#1011](https://github.com/betagouv/csplab/pull/1011))
- ♻️(recruteur-presentation) refactor tests ([#1017](https://github.com/betagouv/csplab/pull/1017))
- 🔒️(recrutement-test) renforcement des tests RBAC pour la gestion des organismes ([#1027](https://github.com/betagouv/csplab/pull/1027))
- ✨(recrutement-infrastructure) get_recrutement_liste exrait les données de la DB ([#1032](https://github.com/betagouv/csplab/pull/1032))
- ♻️(ats-presentation) unify page scaffolding across views ([#1033](https://github.com/betagouv/csplab/pull/1033))
- ✨(recrutement-infrastructure) get_recrutement_kanban exrait les données de la DB ([#1034](https://github.com/betagouv/csplab/pull/1034))
- ♻️(ats-presentation) update sidebar styles ([#1038](https://github.com/betagouv/csplab/pull/1038))
- ♻️(recrutement-infrastructure) use IPage interface instead of ListPage in RecrutementListView ([#1040](https://github.com/betagouv/csplab/pull/1040))
- ✨(ats-presentation) make the vite dev server origin configurable ([#1042](https://github.com/betagouv/csplab/pull/1042))
- ♻️(recrutement-presentation) réorganise les vues recrutements par usage ([#1064](https://github.com/betagouv/csplab/pull/1064))
- ♻️(recrutement-tooling) amélioration de OrganismeFactory, RecruteurFactory et du seed ([#1070](https://github.com/betagouv/csplab/pull/1070))
- ♻️(recrutement-domain) Refacto des Repositories Organisme ([#1073](https://github.com/betagouv/csplab/pull/1073))

### <!-- 4 --> Fixed

- 🐛(recruteur-usecase) wire lister_notes_usecase in its container ([#967](https://github.com/betagouv/csplab/pull/967))
- 🔧(frontend) pin pnpm version from root packageManager ([#949](https://github.com/betagouv/csplab/pull/949))
- 🐛(ats-presentation) fix app mount crash on production build ([#1001](https://github.com/betagouv/csplab/pull/1001))
- 🐛(tooling) skip whitenoise processing for already vite processed assets ([#1021](https://github.com/betagouv/csplab/pull/1021))
- 🐛(ingestion) empêcher le mark_as_upserted quand la publication échoue ([#1029](https://github.com/betagouv/csplab/pull/1029))
- 🐛(ats-presentation) replace deprecated :deep selector usage ([#1044](https://github.com/betagouv/csplab/pull/1044))
- 🐛(recrutement-infrastructure) fix annotations in PostgresRecrutementQueryService ([#1041](https://github.com/betagouv/csplab/pull/1041))
- 🐛(ats-presentation) fix storybook theme management ([#1045](https://github.com/betagouv/csplab/pull/1045))
- 🐛(ingestion) fix education level mapping for NIV_DIPL 6-9 ([#1049](https://github.com/betagouv/csplab/pull/1049))
- 🐛(ingestion) ajouter l'authentification API key sur OffersListView ([#1058](https://github.com/betagouv/csplab/pull/1058))
- 🐛(web) générer une valeur par défaut aléatoire pour WEB_INGESTION_API_KEY ([#1060](https://github.com/betagouv/csplab/pull/1060))
- 🐛(api) autoriser un profil vide dans DescriptionInputSerializer ([#1067](https://github.com/betagouv/csplab/pull/1067))
- 🐛(ingestion) autoriser un champ mission vide dans DescriptionInputSerializer ([#1074](https://github.com/betagouv/csplab/pull/1074))
- 🐛(api) exclure les requêtes API key du throttle UserRateThrottle ([#1085](https://github.com/betagouv/csplab/pull/1085))

## [0.1.13] - 2026-07-16

### <!-- 0 --> Breaking Changes

- ✨(recruteur-presentation) interface mes recrutements update ([#911](https://github.com/betagouv/csplab/pull/911))
- ♻️(recruteur-presentation) interface recrutement detail update ([#912](https://github.com/betagouv/csplab/pull/912))

### <!-- 1 --> Added

- ✨(admin) ajoute un modèle admin readonly pour StatSnapshot ([#894](https://github.com/betagouv/csplab/pull/894))
- ✨(recruteur-domain) ajout de l'aggregat et du modèle Note (partie 1) ([#870](https://github.com/betagouv/csplab/pull/870))
- ✨(recruteur-frontend) update organisme steps ([#880](https://github.com/betagouv/csplab/pull/880))
- ✨(frontend) Composant CspCallout ([#910](https://github.com/betagouv/csplab/pull/910))
- 🔧(identite-presentation) add command to ease user+source creation ([#914](https://github.com/betagouv/csplab/pull/914))
- ✨(ats-presentation) setup mes-recrutements data fetching ([#897](https://github.com/betagouv/csplab/pull/897))
- ✨(ats-presentation) add mes recrutements page tables ([#898](https://github.com/betagouv/csplab/pull/898))
- ✨(ats-presentation) add mes recrutements filter feature ([#899](https://github.com/betagouv/csplab/pull/899))
- ✨(ats-presentation) add simple client search feature for mes recrutements ([#900](https://github.com/betagouv/csplab/pull/900))
- ✨(frontend) add frontend check commands ([#916](https://github.com/betagouv/csplab/pull/916))
- ✨(ats-frontend) Add user guidance for recruitment pipeline steps ([#915](https://github.com/betagouv/csplab/pull/915))
- ✨(recruteur-domain) ajout des usecases de lecture/ecriture des Note (partie 2) ([#878](https://github.com/betagouv/csplab/pull/878))
- ✨(recruteur-domain) des endpoints CRUD pour Note (partie 3) ([#879](https://github.com/betagouv/csplab/pull/879))
- 🎨(identite-presentation) get better admin readibility on profil ([#938](https://github.com/betagouv/csplab/pull/938))
- ✨(recruteur) add entities and orm models for recrutement ([#913](https://github.com/betagouv/csplab/pull/913))
- 🔧(frontend) improve ide setup and dx ([#926](https://github.com/betagouv/csplab/pull/926))
- ✨(ats-presentation) setup single offre view and start candidature list integration ([#946](https://github.com/betagouv/csplab/pull/946))
- ✨(frontend) Add CspSeparator component ([#956](https://github.com/betagouv/csplab/pull/956))
- 🐛(ingestion) filter out non-talentsoft sources in WebSourcesGateway ([#965](https://github.com/betagouv/csplab/pull/965))
- ✨(ingestion) map contract_kind from Talentsoft offers ([#968](https://github.com/betagouv/csplab/pull/968))

### <!-- 2 --> Modified

- ♻️(recruteur-presentation) split views ([#928](https://github.com/betagouv/csplab/pull/928))
- ✨(ingestion-presentation) make management condition optionnal ([#939](https://github.com/betagouv/csplab/pull/939))
- ♻️(frontend) Refacto frontend ([#944](https://github.com/betagouv/csplab/pull/944))
- ✨(recruteur-infrastructure) update models candidature fk etapes ([#943](https://github.com/betagouv/csplab/pull/943))
- 🎨(web-presentation) add webpagination typing ([#957](https://github.com/betagouv/csplab/pull/957))

### <!-- 4 --> Fixed

- 🐛(tooling) résolution des incompatibilités entre la PR de changelog et les actions github ([#895](https://github.com/betagouv/csplab/pull/895))
- 🐛(candidate-infrastructure) update albert new api ([#966](https://github.com/betagouv/csplab/pull/966))

## [0.1.12] - 2026-07-02

### <!-- 0 --> Breaking Changes

- 🐛(web-ingestion) hide source_id from OffersInputSerializer OpenAPI doc ([#800](https://github.com/betagouv/csplab/pull/800))
- 🐛(ingestion) remove trailing slashes from web gateway URLs ([#843](https://github.com/betagouv/csplab/pull/843))
- 🎨(web-presentation) harmonize trailing slash on routes ([#841](https://github.com/betagouv/csplab/pull/841))
- ✨(recruteur) refine recruit steps categories ([#845](https://github.com/betagouv/csplab/pull/845))

### <!-- 1 --> Added

- ✨(ingestion) enrich Offer with new fields from Talentsoft ([#794](https://github.com/betagouv/csplab/pull/794))
- ✨(ci) check pyproject.toml version bump on libs changes ([#801](https://github.com/betagouv/csplab/pull/801))
- ✨(web) modifier plusieurs champs lors de l'upsert d'une offre ([#808](https://github.com/betagouv/csplab/pull/808))
- ✨(ats-presentation) add ats ui component batch ([#795](https://github.com/betagouv/csplab/pull/795))
- ✨(web) add robots meta tag controlled by environment variable ([#810](https://github.com/betagouv/csplab/pull/810))
- ✨(presentation-recruteur) initialisation des interfaces Organisme et Etape de Recrutement d'un Organisme ([#798](https://github.com/betagouv/csplab/pull/798))
- ✨(referentiel) persister les champs additionnels de l'offre ([#809](https://github.com/betagouv/csplab/pull/809))
- ✨(ats-presentation) add pagination component ([#812](https://github.com/betagouv/csplab/pull/812))
- ✨(frontend) Add CspToast notifications component ([#815](https://github.com/betagouv/csplab/pull/815))
- ✨(presentation-pages) render the API business guide markdown doc at /pages/guide_api ([#820](https://github.com/betagouv/csplab/pull/820))
- ✅(ingestion) couvrir le désarchivage d'une offre lors d'un upsert ([#824](https://github.com/betagouv/csplab/pull/824))
- ✨(web) backup the database to Scaleway via a daily Scalingo cron job ([#833](https://github.com/betagouv/csplab/pull/833))
- ✨(audit-domain) ajout du modele AuditLog ([#738](https://github.com/betagouv/csplab/pull/738))
- ✨(recruteur) init recruit steps ([#819](https://github.com/betagouv/csplab/pull/819))
- 🔧(tooling) add django_extensions in dev env ([#826](https://github.com/betagouv/csplab/pull/826))
- ✨(recruteur-presentation) add interface to update organisme steps ([#835](https://github.com/betagouv/csplab/pull/835))
- ✨(ingestion) ajoute l'endpoint GET /offres/sources/:uuid ([#825](https://github.com/betagouv/csplab/pull/825))
- ✨(ingestion) ajoute un champ slug requis au modèle Source ([#837](https://github.com/betagouv/csplab/pull/837))
- ✨(ats-presentation) add generic table component ([#817](https://github.com/betagouv/csplab/pull/817))
- ✨(recruteur-presentation) interface my recruits ([#838](https://github.com/betagouv/csplab/pull/838))
- ✨(ci) create Sentry releases on deploy for web, ocr and ingestion ([#850](https://github.com/betagouv/csplab/pull/850))
- ♻️(referentiel) déplace Source dans la lib partagée referentiel ([#847](https://github.com/betagouv/csplab/pull/847))
- ✨(referentiel) rend les champs client/url optionnels pour les sources API ([#854](https://github.com/betagouv/csplab/pull/854))
- 🔧(web-presentation) add redirection app ([#855](https://github.com/betagouv/csplab/pull/855))
- ✨(ingestion) importe toutes les offres Talentsoft comme webhooks CREE ([#858](https://github.com/betagouv/csplab/pull/858))
- 🐛(ingestion) capture les exceptions Celery dans Sentry ([#861](https://github.com/betagouv/csplab/pull/861))
- ✨(recruteur-presentation) add interface for recrutement details ([#856](https://github.com/betagouv/csplab/pull/856))
- ✨(ats-presentation) wire simple mes-recrutements page ([#851](https://github.com/betagouv/csplab/pull/851))
- ✨(ats-presentation) add generic CspBreadcrumb base component ([#852](https://github.com/betagouv/csplab/pull/852))
- ✨(ats-presentation) add page header component ([#853](https://github.com/betagouv/csplab/pull/853))
- ✨(ats-presentation) add activation behaviour on table cell or row ([#860](https://github.com/betagouv/csplab/pull/860))
- ✨(recruteur-presentation) add seed recruteur datas in management command ([#859](https://github.com/betagouv/csplab/pull/859))
- ✨(frontend) introduce dnd and create CspSortableList component ([#828](https://github.com/betagouv/csplab/pull/828))
- ✨(storybook) Add workflow for on-demand branch previews ([#867](https://github.com/betagouv/csplab/pull/867))
- ✨(ingestion) add retries to Talentsoft token fetch ([#873](https://github.com/betagouv/csplab/pull/873))
- ✨(ingestion) archive les offres absentes de Talentsoft pour une source ([#868](https://github.com/betagouv/csplab/pull/868))
- ✨(ingestion) ajoute la configuration des tâches cron ([#874](https://github.com/betagouv/csplab/pull/874))
- ✨(ingestion) autoriser l'authentification par API key sur OffersBySourceView ([#877](https://github.com/betagouv/csplab/pull/877))
- ✨(front) processus organisme afficher le pipeline actif ([#821](https://github.com/betagouv/csplab/pull/821))
- ✨(ingestion) restreindre l'authentification API key par plages d'IP ([#885](https://github.com/betagouv/csplab/pull/885))
- ♻️(referentiel) sépare IOffersRepository en base et IIngestionOffersRepository ([#887](https://github.com/betagouv/csplab/pull/887))
- ✨(recruteur-domain) add steps updated event and business rules (part1) ([#882](https://github.com/betagouv/csplab/pull/882))
- ✨(stats) ajoute le modèle StatsHistory et la tâche quotidienne de calcul des statistiques ([#884](https://github.com/betagouv/csplab/pull/884))
- ✨(recruteur-usecase) update organisme steps part2 ([#883](https://github.com/betagouv/csplab/pull/883))
- ✨(recruteur) implement update organsime steps part 3 ([#886](https://github.com/betagouv/csplab/pull/886))

### <!-- 2 --> Modified

- 🐛(ingestion) stop sending source per offer when upserting to web ([#802](https://github.com/betagouv/csplab/pull/802))
- ♻️(identite-domain) traduction des erreurs de domaine en FR ([#807](https://github.com/betagouv/csplab/pull/807))
- ✨(ingestion) split process_webhook task by action type ([#805](https://github.com/betagouv/csplab/pull/805))
- ♻️(ddd-domain) simplify domain events interface ([#811](https://github.com/betagouv/csplab/pull/811))
- 🔧(tooling-admin) disable TOTP in dev mode ([#836](https://github.com/betagouv/csplab/pull/836))
- 🔧(tooling) secure the scalingo deployment by explicitly declaring django settings in the startup scripts ([#839](https://github.com/betagouv/csplab/pull/839))
- 🎨(ingestion-domain) add API value in source type ([#842](https://github.com/betagouv/csplab/pull/842))
- ♻️(ingestion) make tests more readable using patch decorator instead of context managers ([#849](https://github.com/betagouv/csplab/pull/849))
- ✨(ats-presentation) prepare sidebar for real navigation ([#846](https://github.com/betagouv/csplab/pull/846))
- ♻️(ingestion) casse le cycle d'import celery_app → container ([#862](https://github.com/betagouv/csplab/pull/862))
- 🎨(ingestion-presentation) let deambiguate sources using their slug in __str__ ([#865](https://github.com/betagouv/csplab/pull/865))
- ✨(ats-presentation) update tabs components to support composed pattern ([#857](https://github.com/betagouv/csplab/pull/857))
- 📝(documentation-domain) imposer les règles métier dans la couche domaine - ADR ([#863](https://github.com/betagouv/csplab/pull/863))
- ♻️(storybook) isolate gh pages deployments in subfolders ([#871](https://github.com/betagouv/csplab/pull/871))
- ♻️(storybook) refactor storybook github actions ([#872](https://github.com/betagouv/csplab/pull/872))
- ♻️(web) rendre les tests plus lisibles en utilisant le decorateur @patch ([#848](https://github.com/betagouv/csplab/pull/848))
- ✨(ci) update SENTRY_PROJECT in web.yml workflow ([#889](https://github.com/betagouv/csplab/pull/889))
- ♻️(ingestion) rend la configuration des identifiants TalentSoft dynamique ([#892](https://github.com/betagouv/csplab/pull/892))

### <!-- 4 --> Fixed

- 🐛(web-infrastructure) run a single Huey scheduler ([#782](https://github.com/betagouv/csplab/pull/782))
- 🐛(ingestion) fix event loop closed error and add timeout to Celery tasks ([#797](https://github.com/betagouv/csplab/pull/797))
- 🐛(tooling-ci) fix removed lint-internal-schema ([#816](https://github.com/betagouv/csplab/pull/816))
- 🐛(tooling) fix installation paths for backup script ([#834](https://github.com/betagouv/csplab/pull/834))
- 📝(ingestion) corriger le schéma OpenAPI de OffersListView pour la pagination ([#875](https://github.com/betagouv/csplab/pull/875))
- 🐛(ingestion) corriger la sérialisation JSON des datetime dans les conditions d'offre ([#888](https://github.com/betagouv/csplab/pull/888))
- 🐛(recruteur-presentation) fix organisme not found ([#893](https://github.com/betagouv/csplab/pull/893))

## [0.1.11] - 2026-06-17

### <!-- 0 --> Breaking Changes

- ♻️(lib-domain) move ddd object in a separate lib in monorepo ([#663](https://github.com/betagouv/csplab/pull/663))
- ♻️(lib-domain) referentiel ([#672](https://github.com/betagouv/csplab/pull/672))
- ♻️(referentiel-infrastructure) renommer l'application django shared en referentiel ([#748](https://github.com/betagouv/csplab/pull/748))
- ✨(web) move source_id to top-level of upsert offers endpoint ([#756](https://github.com/betagouv/csplab/pull/756))

### <!-- 1 --> Added

- ✨(candidate-usecase) add metiers in match cv to opportunities usecase ([#637](https://github.com/betagouv/csplab/pull/637))
- ✨(tooling) add storybook publishing workflow ([#647](https://github.com/betagouv/csplab/pull/647))
- ✨(ingestion) clean a raw offer after loading it ([#640](https://github.com/betagouv/csplab/pull/640))
- ✨(notebook) publish notebook on github pages ([#641](https://github.com/betagouv/csplab/pull/641))
- ✨(ats-presentation) add base icon an button components ([#646](https://github.com/betagouv/csplab/pull/646))
- ✅(tooling) require PR fields ([#652](https://github.com/betagouv/csplab/pull/652))
- 🔧(tooling) run ingestion, ocr and web workflows everytime ([#658](https://github.com/betagouv/csplab/pull/658))
- 🔧(tooling) add workflow to push to main-(ocr|ingestion|web) ([#659](https://github.com/betagouv/csplab/pull/659))
- ✨(web-infrastructure) set offers.source_id as a foreign key ([#651](https://github.com/betagouv/csplab/pull/651))
- 🔧(tooling) no force push on main-* ([#660](https://github.com/betagouv/csplab/pull/660))
- ✨(web) add reference column to offers ([#657](https://github.com/betagouv/csplab/pull/657))
- ✅(tooling) get all commits from the repo ([#661](https://github.com/betagouv/csplab/pull/661))
- ✨(ats-presentation) add content container components ([#687](https://github.com/betagouv/csplab/pull/687))
- ✨(ats-presentation) add badge and avatar components ([#683](https://github.com/betagouv/csplab/pull/683))
- ✨(ats-presentation) add base form components ([#682](https://github.com/betagouv/csplab/pull/682))
- ✨(ingestion-presentation) accept token auth for upsert offer API ([#690](https://github.com/betagouv/csplab/pull/690))
- 🔧(frontend) tests frontend ([#716](https://github.com/betagouv/csplab/pull/716))
- ✨(ingestion) publish offer to web ([#692](https://github.com/betagouv/csplab/pull/692))
- ✨(web) add 2FA authentication on Django admin ([#699](https://github.com/betagouv/csplab/pull/699))
- 🔧(chore) auto-rebase PRs on approval ([#718](https://github.com/betagouv/csplab/pull/718))
- ✨(web-presentation) add a security.txt URL ([#695](https://github.com/betagouv/csplab/pull/695))
- ✨(frontend) create base layout and sidebar ([#701](https://github.com/betagouv/csplab/pull/701))
- ✨(recruteur-domain) add organisme in recruteur contexte ([#681](https://github.com/betagouv/csplab/pull/681))
- ✨(ingestion) store offer archived_at when archiving ([#697](https://github.com/betagouv/csplab/pull/697))
- ✨(web-domain) add candidate candidature ([#685](https://github.com/betagouv/csplab/pull/685))
- ✨(ingestion) save Talensoft webhooks to the database ([#694](https://github.com/betagouv/csplab/pull/694))
- ✨(web) log API requests ([#720](https://github.com/betagouv/csplab/pull/720))
- ✨(web) add APILog in Django Admin as readonly ([#733](https://github.com/betagouv/csplab/pull/733))
- ✨(identite) add first identite endpoint ([#722](https://github.com/betagouv/csplab/pull/722))
- ✨(candidate-application) soumettre candidature usecase ([#729](https://github.com/betagouv/csplab/pull/729))
- ✨(identite-usecase) creer un utilisateur avec un profil agent ([#735](https://github.com/betagouv/csplab/pull/735))
- ✨(identite-usecase) creer un utilisateur avec un profil candidat ([#744](https://github.com/betagouv/csplab/pull/744))
- ✨(ingestion) aggregate and purge API logs daily ([#743](https://github.com/betagouv/csplab/pull/743))
- ✨(users) link users to sources (m:n) and enforce source authorization on ingestion endpoints ([#742](https://github.com/betagouv/csplab/pull/742))
- ✨(candidate) afficher le metier dans la liste des offres ([#747](https://github.com/betagouv/csplab/pull/747))
- ✨(ingestion) type Offer.source_id as UUID and send source_id in publish payload ([#755](https://github.com/betagouv/csplab/pull/755))
- ✨(candidate-infrastructure) submit application implementation ([#753](https://github.com/betagouv/csplab/pull/753))
- ✨(ingestion) process webhooks asynchronously via Celery ([#737](https://github.com/betagouv/csplab/pull/737))
- ✨(web-presentation) login page ui ([#752](https://github.com/betagouv/csplab/pull/752))
- ♻️(ingestion) avoid hardcoding test database URL and recreate test DB from scratch ([#785](https://github.com/betagouv/csplab/pull/785))
- ✨(ats-presentation) add tag component ([#787](https://github.com/betagouv/csplab/pull/787))
- ✨(frontend) get current username in ATS  ([#741](https://github.com/betagouv/csplab/pull/741))
- ✨(frontend) Add tabs component ([#790](https://github.com/betagouv/csplab/pull/790))

### <!-- 2 --> Modified

- 🔧(storybook) update storybook pr preview path ([#650](https://github.com/betagouv/csplab/pull/650))
- ⚡️(users-admin) let update some fields in admin view ([#653](https://github.com/betagouv/csplab/pull/653))
- ♻️(tooling-tests) refactor patching container creation in presentation tests ([#656](https://github.com/betagouv/csplab/pull/656))
- ♻️(ingestion-presentation) isolate ingestion views ([#662](https://github.com/betagouv/csplab/pull/662))
- ♻️(ats-presentation) update components and css classes naming conventions ([#664](https://github.com/betagouv/csplab/pull/664))
- ♻️(ats-presentation) use exact dsfr color tokens ([#679](https://github.com/betagouv/csplab/pull/679))
- ♻️(web) tests organized by layer and contexts ([#673](https://github.com/betagouv/csplab/pull/673))
- ♻️(identite-presentation) transfert users presentation layer to identite ([#728](https://github.com/betagouv/csplab/pull/728))
- ♻️(ingestion-tests) refactor integration container fixtures for more readibility ([#726](https://github.com/betagouv/csplab/pull/726))
- 🔧(pages) configure gh pages to handle custom domain along with default ([#727](https://github.com/betagouv/csplab/pull/727))
- ♻️(ingestion-domain) ajustement des entity_id des entités du domaine ingestion ([#746](https://github.com/betagouv/csplab/pull/746))
- ♻️(tooling) replace pytest.mark.django_db decorator with db fixture in tests ([#745](https://github.com/betagouv/csplab/pull/745))
- ♻️(web-infrastructure) ajout du modele abstrait BaseDatedModel ([#750](https://github.com/betagouv/csplab/pull/750))
- ⚡️(identite-tooling) amélioration des factories Agent et Candidat ([#777](https://github.com/betagouv/csplab/pull/777))
- ♻️(ingestion) apilog should be in web/ingestion ([#778](https://github.com/betagouv/csplab/pull/778))

### <!-- 3 --> Removed

- ♻️(web-infrastructure) remove manager declaration, since default manager is not modified ([#749](https://github.com/betagouv/csplab/pull/749))

### <!-- 4 --> Fixed

- 🐛(storybook) fix storybook deploy workflow ([#649](https://github.com/betagouv/csplab/pull/649))
- 🔧(web) Fix/dependabot vitest node24 ([#674](https://github.com/betagouv/csplab/pull/674))
- 🐛(ats-presentation) fix disabled btn states rendering ([#688](https://github.com/betagouv/csplab/pull/688))
- 🐛(web-ingestion) fix upsert offers payload in API ([#693](https://github.com/betagouv/csplab/pull/693))
- Fix upsert offers test data structure ([#717](https://github.com/betagouv/csplab/pull/717))
- ✅(web) recreate missing indexes ([#719](https://github.com/betagouv/csplab/pull/719))
- 🐛(github-pages) resolve github pages concurrency ([#724](https://github.com/betagouv/csplab/pull/724))
- 🐛(metiers) fix !N! displayed as-is in conditions_particulieres and description ([#739](https://github.com/betagouv/csplab/pull/739))
- Fix fonts for Storybook and local development ([#740](https://github.com/betagouv/csplab/pull/740))
- 💚(storybook) narrow down path detection triggering storybook build ([#751](https://github.com/betagouv/csplab/pull/751))
- ✨(ingestion) lock periodic API log tasks to single execution ([#754](https://github.com/betagouv/csplab/pull/754))
- 🐛(web) fix local run-mvp ([#788](https://github.com/betagouv/csplab/pull/788))
- 🐛(candidate) fk to offer_id require offer_id to be indexed ([#786](https://github.com/betagouv/csplab/pull/786))
- 🐛(web-infrastructure) add missing indexes on pk ([#789](https://github.com/betagouv/csplab/pull/789))
- 🐛(ingestion) run Flower inside web container for Scalingo compatibility ([#784](https://github.com/betagouv/csplab/pull/784))
- 🐛(ingestion) register Celery tasks via include instead of autodiscover ([#783](https://github.com/betagouv/csplab/pull/783))

## [0.1.10] - 2026-06-02

### <!-- 0 --> Breaking Changes

- ♻️(ingestion-presentation) refactor archive offer to use body params + French names ([#580](https://github.com/betagouv/csplab/pull/580))
- ✨(ingestion-domain) add front and back base_url for Source ([#583](https://github.com/betagouv/csplab/pull/583))
- 🏗️(users-infrastructure) switch to custom UserModel - part 1 ([#614](https://github.com/betagouv/csplab/pull/614))
- 🏗️(users-infrastructure) switch to custom UserModel - part 2 ([#616](https://github.com/betagouv/csplab/pull/616))

### <!-- 1 --> Added

- ✨(ingestion) setup logging mecanism ([#578](https://github.com/betagouv/csplab/pull/578))
- ✨(web) setup frontend ([#579](https://github.com/betagouv/csplab/pull/579))
- ✨(ingestion-presentation) add a Source entity and an API to list Sources ([#574](https://github.com/betagouv/csplab/pull/574))
- 📝(ingestion-presentation) update source_id example in API documentation ([#587](https://github.com/betagouv/csplab/pull/587))
- 🔧(ingestion-domain) register Source in Django admin ([#582](https://github.com/betagouv/csplab/pull/582))
- 🔧(ingestion) control logging level with env variable ([#594](https://github.com/betagouv/csplab/pull/594))
- ✨(ingestion) load offer for vacancy webhooks ([#592](https://github.com/betagouv/csplab/pull/592))
- ✨(ingestion-domain) add geographical area to Localisation ([#576](https://github.com/betagouv/csplab/pull/576))
- ✨(ingestion-domain) load Sources on app boot ([#585](https://github.com/betagouv/csplab/pull/585))
- ✨(ingestion-usecase) expose list of metiers endpoint ([#569](https://github.com/betagouv/csplab/pull/569))
- ✨(ingestion) create a shared Talensoft front client ([#599](https://github.com/betagouv/csplab/pull/599))
- ♻️(ingestion-infrastructure) create enums for Talensoft webhooks ([#607](https://github.com/betagouv/csplab/pull/607))
- 🔧(tooling-presentation) bootstrap storybook for ats frontend ([#596](https://github.com/betagouv/csplab/pull/596))
- ✅(candidate-presentation) test a11y for the cv flow ([#464](https://github.com/betagouv/csplab/pull/464))
- 🔧(tooling) add auto assign GitHub Actions workflow ([#606](https://github.com/betagouv/csplab/pull/606))
- ✅(tooling) add task to lint the schema as part of lint ([#608](https://github.com/betagouv/csplab/pull/608))
- ✨(ingestion) introduce a CredentialsStore ([#609](https://github.com/betagouv/csplab/pull/609))
- ✨(ats) authentification des requetes vue django ([#613](https://github.com/betagouv/csplab/pull/613))
- 📝(tooling-domain) aggregate root ([#621](https://github.com/betagouv/csplab/pull/621))
- ✨(ingestion-infrastructure) save RawOffer to database ([#610](https://github.com/betagouv/csplab/pull/610))
- ✨(ingestion) expose offers/upsert endpoint ([#547](https://github.com/betagouv/csplab/pull/547))
- ✨(web-infrastructure) add source_id to offer ([#642](https://github.com/betagouv/csplab/pull/642))
- ✨(ats-domain) add organisme in identite context ([#624](https://github.com/betagouv/csplab/pull/624))
- ✨(frontend) interception et gestion des erreurs frontend ([#629](https://github.com/betagouv/csplab/pull/629))
- ♻️(ingestion) add Talensoft offer status for draft ([#627](https://github.com/betagouv/csplab/pull/627))
- ✨(web-infrastructure) backfill source_id for offers ([#643](https://github.com/betagouv/csplab/pull/643))
- ✨(users-presentation) mise en place de l'authentification par email-password ([#639](https://github.com/betagouv/csplab/pull/639))

### <!-- 2 --> Modified

- ♻️(ingestion-infrastructure) standardise method names: get_xxxx for retrieval operations ([#568](https://github.com/betagouv/csplab/pull/568))
- ♻️(ingestion-presentation) move files related to archive offer ([#532](https://github.com/betagouv/csplab/pull/532))
- ♻️(ingestion) log status_id for unhandled webhooks ([#590](https://github.com/betagouv/csplab/pull/590))
- ♻️(ingestion-presentation) change API URLs to v1 scope ([#588](https://github.com/betagouv/csplab/pull/588))
- ✅(tooling) refactor common GitHub Actions ([#593](https://github.com/betagouv/csplab/pull/593))
- ♻️(ingestion:presentation) refacto to prepare list of metiers endpoint ([#603](https://github.com/betagouv/csplab/pull/603))
- ♻️(candidate-presentation) update file input progressive enhancement on mobile ([#465](https://github.com/betagouv/csplab/pull/465))
- 🔧(tooling) update eslint and vscode formatting config ([#612](https://github.com/betagouv/csplab/pull/612))
- 🏗️(users-infrastructure) switch to custom UserModel - part 3 - enforce username to be an UUID ([#620](https://github.com/betagouv/csplab/pull/620))
- ⚡️(users-infrastructure) revert to login with email ([#630](https://github.com/betagouv/csplab/pull/630))
- (users-infrastructure) the very last step of the custom user model migration ([#632](https://github.com/betagouv/csplab/pull/632))
- 🔧(ingestion) run database migrations in a one-off process ([#628](https://github.com/betagouv/csplab/pull/628))

### <!-- 4 --> Fixed

- 🐛(tooling) fix path for schema generation in CI ([#581](https://github.com/betagouv/csplab/pull/581))
- 🐛(tooling) run djlint in CI ([#584](https://github.com/betagouv/csplab/pull/584))
- 🐛(ingestion) update status_id for archived status ([#598](https://github.com/betagouv/csplab/pull/598))
- 🐛(ingestion) split Talensoft front and back env variables ([#600](https://github.com/betagouv/csplab/pull/600))
- 🔧(ingestion) update sources endpoint ([#602](https://github.com/betagouv/csplab/pull/602))
- 🐛(ingestion-infrastructure) fix sources migration ([#604](https://github.com/betagouv/csplab/pull/604))
- 🐛(ingestion-domain) set default values for source.id and source.source_id ([#605](https://github.com/betagouv/csplab/pull/605))
- 🐛(ingestion-infrastructure) add missing migration file ([#615](https://github.com/betagouv/csplab/pull/615))
- 🔧(tooling-presentation) use npm sass for mvp cv ([#622](https://github.com/betagouv/csplab/pull/622))
- ♻️(tooling) Git ignore mypy cache ([#626](https://github.com/betagouv/csplab/pull/626))
- 🐛(web-infrastructure) fix archive offer container wiring ([#644](https://github.com/betagouv/csplab/pull/644))
- 🐛(ingestion) postdeploy is the appropriate name ([#645](https://github.com/betagouv/csplab/pull/645))

## [0.1.9] - 2026-05-19

### <!-- 0 --> Breaking Changes

- ♻️(web) rename tycho into web ([#515](https://github.com/betagouv/csplab/pull/515))

### <!-- 1 --> Added

- ✨(candidate) category filter now includes A+ ([#482](https://github.com/betagouv/csplab/pull/482))
- ✨(ingestion-domain) map APLUS category in offers cleaner ([#486](https://github.com/betagouv/csplab/pull/486))
- ✨(tooling) boostrap playwright e2e tests suite ([#490](https://github.com/betagouv/csplab/pull/490))
- ✅(candidate-presentation) add main e2e tests for cv flow ([#460](https://github.com/betagouv/csplab/pull/460))
- ✅(candidate-presentation) add secondary e2e tests ([#461](https://github.com/betagouv/csplab/pull/461))
- ✅(candidate-presentation) add keyboard navigation e2e test  ([#463](https://github.com/betagouv/csplab/pull/463))
- ✨(candidate) add terms static page ([#227](https://github.com/betagouv/csplab/pull/227))
- ✨(candidate) add a11y static page ([#224](https://github.com/betagouv/csplab/pull/224))
- ✨(candidate) add privacy static page ([#226](https://github.com/betagouv/csplab/pull/226))
- ✨(candidate) add legal notice static page ([#225](https://github.com/betagouv/csplab/pull/225))
- ✅(candidate-presentation) update static pages test ([#499](https://github.com/betagouv/csplab/pull/499))
- ✨(ingestion) create new ingestion app ([#493](https://github.com/betagouv/csplab/pull/493))
- 🔧(project) add test-cov in make file ([#498](https://github.com/betagouv/csplab/pull/498))
- ✨(api) add list offers endpoint ([#440](https://github.com/betagouv/csplab/pull/440))
- ✨(ingestion-api) add TalentSoft webhook endpoint ([#500](https://github.com/betagouv/csplab/pull/500))
- ✨(candidate) add get opportunity detail usecase with metiers ([#487](https://github.com/betagouv/csplab/pull/487))
- ✨(ingestion) handle webhooks to archive offers ([#512](https://github.com/betagouv/csplab/pull/512))
- 🔧(tooling) make sure OpenAPI is up-to-date ([#546](https://github.com/betagouv/csplab/pull/546))
- 💎(candidate-presentation) display job in offer drawer ([#550](https://github.com/betagouv/csplab/pull/550))
- ✨(ingestion) add vectorization implementation for metiers ([#551](https://github.com/betagouv/csplab/pull/551))

### <!-- 2 --> Modified

- 🔧(tooling-presentation) async tasks in dev: reduce footprint using 'immediate' setup for huey ([#483](https://github.com/betagouv/csplab/pull/483))
- ♻️(ocr) Replace deprecated Pydantic Config with SettingsConfigDict ([#489](https://github.com/betagouv/csplab/pull/489))
- 🔧(tooling-tests) restore coverage computation, parallelize e2e tests ([#494](https://github.com/betagouv/csplab/pull/494))
- 🎨(tooling-factory) refactor OfferFactory ([#514](https://github.com/betagouv/csplab/pull/514))
- ✅(tooling-test) mv test_interface_aware_mock to web ([#529](https://github.com/betagouv/csplab/pull/529))
- 💎(candidate-presentation) remove icon from cv analysis launch cta ([#530](https://github.com/betagouv/csplab/pull/530))
- ⚡️(ingestion-usecase) let list_offers usecase handle pagination ([#513](https://github.com/betagouv/csplab/pull/513))

### <!-- 3 --> Removed

- 🔥(candidate-presentation) drop existing view tests covered by e2e ([#462](https://github.com/betagouv/csplab/pull/462))

### <!-- 4 --> Fixed

- ✨(shared) unarchive an offer received from load_offers ([#492](https://github.com/betagouv/csplab/pull/492))
- 🐛(ingestion) set the Python version ([#501](https://github.com/betagouv/csplab/pull/501))
- 🐛(ingestion-api) read expires from request headers ([#505](https://github.com/betagouv/csplab/pull/505))
- ⚡️(api-presentation) prevent DB dynamic inspection when using API schema for documentation purposes ([#504](https://github.com/betagouv/csplab/pull/504))
- 🐛(ingestion-api) handle unencoded + in signature ([#506](https://github.com/betagouv/csplab/pull/506))
- 🐛(ingestion-infrastructure) isolate and log raw_documents in error instead of raising error to let next raw_documents be loaded ([#509](https://github.com/betagouv/csplab/pull/509))
- 🐛(ingestion-infrastructure) rename columns for ConcoursCleaner ([#511](https://github.com/betagouv/csplab/pull/511))
- 🐛(ingestion-infrastructure) make ministry mapping more robust ([#548](https://github.com/betagouv/csplab/pull/548))

## [0.1.8] - 2026-05-06

### <!-- 1 --> Added

- 🔧(tooling) add optional layer in commit templates ([#417](https://github.com/betagouv/csplab/pull/417))
- ✨(ingestion) add delete to vector repository ([#421](https://github.com/betagouv/csplab/pull/421))
- 🔧(tooling) add make run-mvp for all mvp services at once ([#420](https://github.com/betagouv/csplab/pull/420))
- ✨(ingestion-infrastructure) setup TalentsoftBackClient ([#425](https://github.com/betagouv/csplab/pull/425))
- 💎(candidate-presentation) expose organisation or ministry in opportunity cards and drawers ([#443](https://github.com/betagouv/csplab/pull/443))
- ✨(api) setup api documentation ([#396](https://github.com/betagouv/csplab/pull/396))
- ✨(ingestion-usecase) archive offers ([#455](https://github.com/betagouv/csplab/pull/455))
- 🎨(ingestion-presentation) get better endpoint documentation ([#480](https://github.com/betagouv/csplab/pull/480))

### <!-- 2 --> Modified

- 🎨(tooling) replace stdout with loggers ([#413](https://github.com/betagouv/csplab/pull/413))
- 🔥(candidate-presentation) delete unused search corps feature ([#437](https://github.com/betagouv/csplab/pull/437))
- 🎨(tooling) refactor logging to use lazy string interpolation ([#412](https://github.com/betagouv/csplab/pull/412))
- 💎(candidate-presentation) update mvp cv styles and content ([#441](https://github.com/betagouv/csplab/pull/441))
- ♻️(shared) embedding service async ([#442](https://github.com/betagouv/csplab/pull/442))
- ♻️(shared) regorganize tests ([#451](https://github.com/betagouv/csplab/pull/451))
- 💎(candidate-presentation) allow closing drawer modal from browser back navigation ([#444](https://github.com/betagouv/csplab/pull/444))
- ♻️(tycho) make test containers independent ([#457](https://github.com/betagouv/csplab/pull/457))
- ♻️(shared) rename find_by_xx methods to get_by_xx ([#458](https://github.com/betagouv/csplab/pull/458))
- 🔧(ingestion-infrastructure) admin - update list_display and list_filter to visualize ingestion workflow ([#469](https://github.com/betagouv/csplab/pull/469))
- ♻️(tycho) homogenise tests and refactoring factories and fixtures ([#467](https://github.com/betagouv/csplab/pull/467))

### <!-- 3 --> Removed

- 🔥(ingestion-infrastructure) remove unused config, dtos and lib ([#459](https://github.com/betagouv/csplab/pull/459))

### <!-- 4 --> Fixed

- 🐛(tycho:candidate) reflect active filters in UI on page load ([#380](https://github.com/betagouv/csplab/pull/380))
- 🐛(tooling) fix vscode python interpreter path ([#439](https://github.com/betagouv/csplab/pull/439))
- ✨(ingestion) Prevent failed documents from remaining in a pending state and being reprocessed ([#452](https://github.com/betagouv/csplab/pull/452))
- 🔒️(config) set an appropriate key size ([#474](https://github.com/betagouv/csplab/pull/474))
- ⬆️(ingestion-infrastructure) add python-dateutil for relativedelta usage in archive_offers ([#477](https://github.com/betagouv/csplab/pull/477))
- 🐛(ingestion-presentation) remove unused mandatory updated_before arg ([#479](https://github.com/betagouv/csplab/pull/479))
- ✅(ingestion) autoclose worker thread connections in tests ([#478](https://github.com/betagouv/csplab/pull/478))

## [0.1.7] - 2026-04-22

### <!-- 0 --> Breaking Changes

- ✨(async) setup broker and queue ([#376](https://github.com/betagouv/csplab/pull/376))

### <!-- 1 --> Added

- 🔧(accessibility) add automated accessibility testing with pytest-playwright and axe-playwright-python ([#157](https://github.com/betagouv/csplab/pull/157))
- 🔧(project) add port override ([#391](https://github.com/betagouv/csplab/pull/391))
- ✨(tycho:domain) load metiers data ([#397](https://github.com/betagouv/csplab/pull/397))
- ✨(tycho-ingestion) clean metiers ([#398](https://github.com/betagouv/csplab/pull/398))
- ✨(tycho-ingestion) add task for clean metiers ([#414](https://github.com/betagouv/csplab/pull/414))

### <!-- 2 --> Modified

- ✨(candidate) send process uploaded cv usecase to tasks broker ([#377](https://github.com/betagouv/csplab/pull/377))
- 🔧(tooling) disable periodic tasks in dev ([#390](https://github.com/betagouv/csplab/pull/390))
- ✨(ingestion) enqueue periodiq vectorization and cleaning tasks ([#381](https://github.com/betagouv/csplab/pull/381))
- ♻️(tycho:ingestion) use async http client ([#389](https://github.com/betagouv/csplab/pull/389))

### <!-- 3 --> Removed

- 🔥(notebook) good bye es ([#370](https://github.com/betagouv/csplab/pull/370))
- 🔥(shared) remove VectorizedDocumentModel and pgvector_repository ([#385](https://github.com/betagouv/csplab/pull/385))
- 🔥(shared) remove pgvector lib ([#386](https://github.com/betagouv/csplab/pull/386))

### <!-- 4 --> Fixed

- 🐛(candidate) make sure drawer opens after filtering occured ([#374](https://github.com/betagouv/csplab/pull/374))
- 🐛(ingestion) let load_offers task call load_offers_usecase, instead of load_documents_usecase ([#393](https://github.com/betagouv/csplab/pull/393))
- 🐛(tooling) make bootstrap work on fresh setup ([#399](https://github.com/betagouv/csplab/pull/399))

## [0.1.6] - 2026-04-07

### <!-- 1 --> Added

- 🤸(tycho:candidate) add live region to announce results to screen readers ([#353](https://github.com/betagouv/csplab/pull/353))
- 💎(candidate) add loading opacity on results zone during htmx swap ([#352](https://github.com/betagouv/csplab/pull/352))
- ✨(candidate) add deep filters to match cv to opportunities ([#355](https://github.com/betagouv/csplab/pull/355))
- ✨(ingestion) add find_by_external_ids in raw_document repository ([#345](https://github.com/betagouv/csplab/pull/345))
- ✨(ingestion) add get_detail in talentsoft client ([#344](https://github.com/betagouv/csplab/pull/344))
- ✨(tycho:candidate) add deep filters to cv_flow view ([#357](https://github.com/betagouv/csplab/pull/357))
- ✨(ingestion) map categories to offers ([#362](https://github.com/betagouv/csplab/pull/362))
- ✨(tycho:candidate) add Matomo analytics for candidate journey ([#358](https://github.com/betagouv/csplab/pull/358))

### <!-- 2 --> Modified

- ✨(candidate) add progressive enhancement to opportunity detail trigger ([#348](https://github.com/betagouv/csplab/pull/348))
- ✨(ingestion) load detailed offers (usecase and commnand) ([#342](https://github.com/betagouv/csplab/pull/342))
- ♻️(candidate) refactor CV results view into use case + presenter ([#361](https://github.com/betagouv/csplab/pull/361))
- 🐛(tooling) fix dev static management ([#360](https://github.com/betagouv/csplab/pull/360))

### <!-- 3 --> Removed

- 🔥(ingestion) remove ability from load_documents (command and strategy) to handle ingestion of the offers ([#350](https://github.com/betagouv/csplab/pull/350))

### <!-- 4 --> Fixed

- 🐛(tycho:candidate) delete max tokens contraints for experimented cv ([#341](https://github.com/betagouv/csplab/pull/341))
- 🐛(tycho:candidate) fix toast alert positioning and close button ([#354](https://github.com/betagouv/csplab/pull/354))
- 💚(tycho) fix ci qdrant ([#356](https://github.com/betagouv/csplab/pull/356))

## [0.1.5] - 2026-03-24

### <!-- 1 --> Added

- ✨(candidate) push cv results filter params in url and implement simple pagination ([#274](https://github.com/betagouv/csplab/pull/274))
- 🤸(tycho) add skip links for accessibility ([#275](https://github.com/betagouv/csplab/pull/275))
- ✨(candidate) implement filter fieldset tooltips ([#276](https://github.com/betagouv/csplab/pull/276))
- 🤸(tycho:candidate) add live region to processing page polling and respect reduced motion preference ([#310](https://github.com/betagouv/csplab/pull/310))
- 🔧(dev) add auto-reload and django-browser-reload integration ([#277](https://github.com/betagouv/csplab/pull/277))
- 🎉(ocr) init ocr as a service ([#319](https://github.com/betagouv/csplab/pull/319))
- 🔒️(ocr) add private routes with authentication ([#322](https://github.com/betagouv/csplab/pull/322))
- 🔧(ocr) sent errors to sentry ([#324](https://github.com/betagouv/csplab/pull/324))
- ✨(tycho) qdrant implementation for vector db ([#316](https://github.com/betagouv/csplab/pull/316))
- ✨(ocr) add text extraction ([#327](https://github.com/betagouv/csplab/pull/327))
- ✨(ingestion) resilient mini batch clean documents ([#329](https://github.com/betagouv/csplab/pull/329))
- ✨(tycho) implementation of soveraign ocr ([#332](https://github.com/betagouv/csplab/pull/332))

### <!-- 2 --> Modified

- 🔧(tycho:candidate) improve meta tags ([#308](https://github.com/betagouv/csplab/pull/308))
- 🤸(candidate) remove redundant main role ([#309](https://github.com/betagouv/csplab/pull/309))
- 🤸(tycho:candidate) add a11y sr-only hints on result cards and drawer ([#311](https://github.com/betagouv/csplab/pull/311))
- 🎨(candidate) reactivate assertion on scoring ([#281](https://github.com/betagouv/csplab/pull/281))

### <!-- 4 --> Fixed

- 🤸(a11y) fix cv results page title hierarchy ([#315](https://github.com/betagouv/csplab/pull/315))
- 🤸(tycho:candidate) hide drag-drop text from AT in dropzone ([#314](https://github.com/betagouv/csplab/pull/314))
- 🐛(ingestion) fix and test datetime for RawDocument and Offer when upserting ([#287](https://github.com/betagouv/csplab/pull/287))
- ⬆️(ocr) add httpx for sentry_sdk ([#325](https://github.com/betagouv/csplab/pull/325))
- 🚀(ocr) add popper-utils for scalingo ([#330](https://github.com/betagouv/csplab/pull/330))

## [0.1.4] - 2026-03-10

### <!-- 1 --> Added

- 🔧(backend) let add custom domain to allowed hosts in dev ([#206](https://github.com/betagouv/csplab/pull/206))
- ✨(tycho:candidate) integrate tally form in no results scenario for user feedback ([#245](https://github.com/betagouv/csplab/pull/245))
- 🔒️(security) setup Cross-Origin Opener Policy and HTTP Strict Transport Security, make default clickjacking setup explicit, use secure cookies ([#248](https://github.com/betagouv/csplab/pull/248))
- 🔒️(security) setup Content Security Policies ([#247](https://github.com/betagouv/csplab/pull/247))
- ✨(candidate) add opportunity detail drawers ([#254](https://github.com/betagouv/csplab/pull/254))
- ✨(candidate) add simple client opportunity user feedback mechanism ([#260](https://github.com/betagouv/csplab/pull/260))
- ✨(candidate) add feedback modal and trigger button in cv results page when matching return results ([#261](https://github.com/betagouv/csplab/pull/261))
- ✨(tycho) add field in admin raw documents for better data wrangling ([#285](https://github.com/betagouv/csplab/pull/285))

### <!-- 2 --> Modified

- ♻️(tycho:candidate) update results page styles and filtering logic ([#196](https://github.com/betagouv/csplab/pull/196))
- 💎(candidate) update cv upload page styles ([#219](https://github.com/betagouv/csplab/pull/219))
- 💎(candidate) update cv processing page styles ([#223](https://github.com/betagouv/csplab/pull/223))
- 🐛(candidate) fix albert ocr implementation ([#246](https://github.com/betagouv/csplab/pull/246))
- ♻️(tooling) preliminary refactoring before #204 ([#242](https://github.com/betagouv/csplab/pull/242))
- ✨(candidate) create error static pages ([#228](https://github.com/betagouv/csplab/pull/228))
- ♻️(candidate) refactor opportunity drawer components ([#262](https://github.com/betagouv/csplab/pull/262))
- ⚡️(db) add HnswIndex ([#269](https://github.com/betagouv/csplab/pull/269))
- ⚡️(candidate) remove duplicates queries ([#271](https://github.com/betagouv/csplab/pull/271))
- 🧩(candidate) hide inactive header actions ([#288](https://github.com/betagouv/csplab/pull/288))

### <!-- 4 --> Fixed

- 🐛(tooling) align git commit hook with new cz emojis config ([#221](https://github.com/betagouv/csplab/pull/221))
- 🔧(tooling) make sure both vscode djlint and cli djlint use same config ([#220](https://github.com/betagouv/csplab/pull/220))
- 🐛(tooling) align git commit hook with new cz emojis config ([#222](https://github.com/betagouv/csplab/pull/222))
- 🐛(candidate) fix concours card props ([#231](https://github.com/betagouv/csplab/pull/231))
- 🐛(ingestion) fix VectorizedDocumentModel unicity constraint ([#233](https://github.com/betagouv/csplab/pull/233))
- 🎨(candidate) fix unproperly formatted partial ([#244](https://github.com/betagouv/csplab/pull/244))
- 🐛(ingestion) add APHP in FPH verse ([#234](https://github.com/betagouv/csplab/pull/234))
- ✨(ingestion) vectorize only pending documents ([#204](https://github.com/betagouv/csplab/pull/204))
- 🐛(candidate) allow for optionnal field in cv experience ([#256](https://github.com/betagouv/csplab/pull/256))
- 🐛(security) fix request.csp_nonce into csp_nonce ([#267](https://github.com/betagouv/csplab/pull/267))
- 🔒️(tycho) fix CSP nonces on all script tags ([#265](https://github.com/betagouv/csplab/pull/265))
- 🐛(candidate) fix htmx targetError on poll-to-results transition ([#264](https://github.com/betagouv/csplab/pull/264))
- 🐛(candidate) fix opportunity variable reference in feedback component inclusion ([#270](https://github.com/betagouv/csplab/pull/270))
- 🐛(ingestion) add updated_at in load_documents upsert_batch ([#286](https://github.com/betagouv/csplab/pull/286))

## [0.1.3] - 2026-02-24

### <!-- 0 --> Breaking Changes

- ♻️(ingestion) replace entities id with uuid ([#201](https://github.com/betagouv/csplab/pull/201))

### <!-- 1 --> Added

- 🔧(tooling) add django debug toolbar in dev settings ([#186](https://github.com/betagouv/csplab/pull/186))
- 🔧(tooling) update sentry config ([#192](https://github.com/betagouv/csplab/pull/192))
- ✨(ingestion) add fields to optimize ingestion by batch ([#208](https://github.com/betagouv/csplab/pull/208))
- ✨(candidate) add details if json parsing error ([#217](https://github.com/betagouv/csplab/pull/217))

### <!-- 2 --> Modified

- ♻️(admin) refactor admins, set fields read-only ([#184](https://github.com/betagouv/csplab/pull/184))
- 🔧(tooling) let use custom third parties endpoint in dev mode, and set explicit fake value for override test vars ([#188](https://github.com/betagouv/csplab/pull/188))
- 🔧(tooling) catch the messages sent to the loggers into the console ([#194](https://github.com/betagouv/csplab/pull/194))
- ♻️(ingestion) split compositedocumentrepository into document repository and document gateway ([#212](https://github.com/betagouv/csplab/pull/212))
- ♻️(tycho) simplify config for envs ([#215](https://github.com/betagouv/csplab/pull/215))

### <!-- 4 --> Fixed

- 💚(tooling) disable PR-title-format on push ([#207](https://github.com/betagouv/csplab/pull/207))

## [0.1.2] - 2026-02-11

### <!-- 1 --> Added

- Offers ingestion - load document - technical improvements ([#107](https://github.com/betagouv/csplab/pull/107))
- 76 ingestion offers clean ([#138](https://github.com/betagouv/csplab/pull/138))
- ✨(tycho:ingestion) offers ingestion - load documents - use case implementation ([#120](https://github.com/betagouv/csplab/pull/120))
- ✨(tycho:candidate) add initialize cv_metadatas usecase
- ✨(candidate) add simple cv results page
- ✨(candidate) Integrate template and components for candidate cv results page
- ✨(candidate) setup simple htmx filtering for cv results page
- 🔒️(api) make all endpoints authenticated access only with jwt authent
- ✨(tycho:candidate) instanciate process_uploaded_cv_usecase in CVUploadView ([#161](https://github.com/betagouv/csplab/pull/161))
- ✨(candidate) handle CV errors in candidate flow ([#164](https://github.com/betagouv/csplab/pull/164))
- ✨(candidate) instanciate match cv to opportunities ([#167](https://github.com/betagouv/csplab/pull/167))
- 💄(tycho:candidate) add CSP images required for next integration tasks ([#179](https://github.com/betagouv/csplab/pull/179))
- ✨(test:tycho) update test command to accept additional arguments (allows filtering) ([#178](https://github.com/betagouv/csplab/pull/178))

### <!-- 2 --> Modified

- ✨(tycho:ingestion) let clean_documents command accept OFFERS document type ([#152](https://github.com/betagouv/csplab/pull/152))
- ✨(tycho:candidate) update process uploaded cv usecase ([#160](https://github.com/betagouv/csplab/pull/160))
- ✨(tycho:candidate) add polling in match cv to opportunities ([#163](https://github.com/betagouv/csplab/pull/163))
- ✨(ingestion) vectorize offers ([#166](https://github.com/betagouv/csplab/pull/166))
- ✨(candidate)  setup htmx and polling ([#162](https://github.com/betagouv/csplab/pull/162))
- 🐛(candidate) fix polling over-swapping content ([#165](https://github.com/betagouv/csplab/pull/165))
- ✨(ingestion) let clean_documents iterate over sliced dataset ([#171](https://github.com/betagouv/csplab/pull/171))
- 💄 (tycho:candidate) update global partials styles ([#182](https://github.com/betagouv/csplab/pull/182))
- 💄(tycho:candidate) update homepage template and styles ([#180](https://github.com/betagouv/csplab/pull/180))

### <!-- 4 --> Fixed

- 🐛(tycho) fix config tycho with django 6 ([#151](https://github.com/betagouv/csplab/pull/151))
- 🐛(tycho:ingestion) fix localisation and reference cleaner ([#154](https://github.com/betagouv/csplab/pull/154))
- 🐛(ingestion) fix errors preventing clean offers usecase saving in db ([#168](https://github.com/betagouv/csplab/pull/168))
- 🐛(shared) update CorpsModel and VectorizedDocumentsModel for instantiate match cv necessity ([#183](https://github.com/betagouv/csplab/pull/183))

## [0.1.1] - 2026-01-27

### <!-- 1 --> Added

- ✨(tycho:ingestion) define entities and value objects for offers
- 🔧(project) share vscode config ([#55](https://github.com/betagouv/csplab/pull/55))
- ✨ (tycho:candidate) add openai implementation for cv ocr ([#46](https://github.com/betagouv/csplab/pull/46))
- (project) add djLint for Django template linting and formatting ([#101](https://github.com/betagouv/csplab/pull/101))
- 🔧(tycho) configure Sass tooling ([#100](https://github.com/betagouv/csplab/pull/100))
- ✨(tycho:ingestion) add offer repository ([#103](https://github.com/betagouv/csplab/pull/103))
- Integrate candidate CV upload page ([#53](https://github.com/betagouv/csplab/pull/53))
- ✨(tycho:candidate) integrate minimal CV processing page ([#102](https://github.com/betagouv/csplab/pull/102))
- (tycho) Add talentsoft front office client to collect offers ([#95](https://github.com/betagouv/csplab/pull/95))
- Editor front-tooling upgrade (prettier, stylelint) ([#121](https://github.com/betagouv/csplab/pull/121))

### <!-- 2 --> Modified

- 🔧(tooling) ignore docker-compose.override.yml for local port customization ([#80](https://github.com/betagouv/csplab/pull/80))
- 109 Refactoriser le css existant en scss modulaire ([#115](https://github.com/betagouv/csplab/pull/115))
- Setup and enforce proper SCSS coding styles ([#122](https://github.com/betagouv/csplab/pull/122))
- ✨(tycho:ingestion) update offer entity and value objects ([#128](https://github.com/betagouv/csplab/pull/128))
- ♻️(tycho:ingestion) refactor clean tests ([#130](https://github.com/betagouv/csplab/pull/130))

### <!-- 3 --> Removed

- 🔧(tycho:candidate) remove redundant search path from candidate URLs ([#92](https://github.com/betagouv/csplab/pull/92))

### <!-- 4 --> Fixed

- 🔧(tooling:mypy) update python version for mypy, update domain/types.py syntax ([#110](https://github.com/betagouv/csplab/pull/110))

## [0.1.0] - 2026-01-13

### <!-- 1 --> Added

- ✨(tycho:ingestion) set-up ingestion and load CORPS documents
- 🔧(tycho) add CSRF_TRUSTED_ORIGINS necessary for deployment on https ([#15](https://github.com/betagouv/csplab/pull/15))
- ✨(tycho:ingestion) add custom django commands to launch usecases
- ✨(tycho:candidate) add retrieve corps usecase
- ✨(tycho:candidate) add template for semantic search
- ✨(tycho:ingestion) ingest concours from greco csv
- ✨(tycho:candidate) add process cv usecase
- ✨(tycho:candidate) add match cv to opportunities usecase ([#31](https://github.com/betagouv/csplab/pull/31))
- 🎨(tooling) add a template for PR ([#34](https://github.com/betagouv/csplab/pull/34))
- 📝(tooling) add issue templates ([#57](https://github.com/betagouv/csplab/pull/57))
- 👷(tooling) check PR label for changelog generation ([#50](https://github.com/betagouv/csplab/pull/50))
- 👷(tooling) automate changelog and releases ([#56](https://github.com/betagouv/csplab/pull/56))
- 🔧(tooling) use N-1 processors to launch tycho tests suite ([#83](https://github.com/betagouv/csplab/pull/83))

### <!-- 2 --> Modified

- 🐛(tycho:candidate) fix template tags ([#26](https://github.com/betagouv/csplab/pull/26))
- 🐛(tycho) fix concurrency pb caused by container singletons ([#29](https://github.com/betagouv/csplab/pull/29))
- 📝(tooling) rendre possible l'utilisation des apps python (tycho & notebook) hors docker ([#35](https://github.com/betagouv/csplab/pull/35))
- 🏗️(tooling) PR template & fixup message ([#42](https://github.com/betagouv/csplab/pull/42))
- 🎨(backend) reorganise tycho codebase ([#44](https://github.com/betagouv/csplab/pull/44))
- ✨(tycho:candidate) home page integration ([#37](https://github.com/betagouv/csplab/pull/37))
- ♻️(backend) use fixtures instead of setup methods to make container in tests ([#59](https://github.com/betagouv/csplab/pull/59))
- 🔧(tooling) frenchification of issue templates ([#85](https://github.com/betagouv/csplab/pull/85))

### <!-- 3 --> Removed

- 🏗️(tooling) reduce overhead in local Python application execution ([#36](https://github.com/betagouv/csplab/pull/36))
- 🔧(project) delete commit-format job from merge on main events ([#48](https://github.com/betagouv/csplab/pull/48))

### <!-- 4 --> Fixed

- 🔧(tycho) fix coverage computation ([#79](https://github.com/betagouv/csplab/pull/79))

<!-- generated by git-cliff -->
