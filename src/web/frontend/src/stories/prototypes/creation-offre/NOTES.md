# Proto « Création d'offres »

Statut : À arbitrer
Périmètre actif : création manuelle d'offres sans autorisation (lot de janvier) et exploration UX du circuit d'autorisation.
Passe en cours : aucune.
Décisions actées : cadre de champ commun (`ChampSimple`), barre d'erreur dans la marge (PR #2924 fusionnée sur `main`), mise en page DSFR en trois zones, barre d'actions fixe en bas, compétences sur une colonne avec `CspSegmentedControl`, texte d'aide du champ « Adresse » à l'étape 4 (retour Alice sur #2972, critère 4 de #2961), verrouillage des sept champs autorisés une fois l'accord donné (point PO du 17/12/2026), en-tête d'offre sur une ligne avec badge et `CspMetaList`, indicateurs de navigation dans la barre d'onglets, titres en gras par défaut dans `index.css` (18/12/2026), onglet « À autoriser » avant « En préparation » comme entrée du valideur, affiché par défaut (après le retour d'Alice, 21/12/2026 ; à confirmer par la PO), avec un sélecteur « À traiter / Traitées » et sans page dédiée « Autorisations » dans le menu ni filtre « À autoriser par moi » (commentaire de Marion, choix d'Alice, 30/12/2026), enregistrement du brouillon à chaque changement d'étape, avec « Enregistrer et continuer » et « Enregistrer et quitter » (21/12/2026 ; critère 21 de #2940, à confirmer par l'équipe), liste des étapes avec le nombre de champs à remplir sous le titre (21/12/2026), et un champ par ligne dans les formulaires (21/12/2026).
Options ouvertes : encadrement des sections de lecture, fenêtre des champs obligatoires (#2940), références du poste sur place, signalement sobre des champs verrouillés.

## Manques design system relevés

- `CspButton` : pas de variante pour une action destructive ; le bouton rouge « Supprimer le brouillon » est fait dans le prototype (`SupprimerBrouillon.vue`, couleurs `--background-action-high-error*` du DSFR).

## Point produit et pistes d'exploration sur l'autorisation (17/12/2026)

Synthèse de la présentation du 17/12/2026 (Hex `1797517785246-18841`) et de la spécification PO :
- L'autorisation est une contrainte ajoutée au cycle de vie de l'offre (un seul formulaire), paramétrable au niveau de l'organisme avec des valideurs nominatifs.
- Fréquence attendue : quelques demandes par jour dans un organisme mature (SPM), jusqu'à une dizaine par jour dans un ministère à services déconcentrés.
- Une fois l'autorisation accordée (y compris offre en ligne), les 7 champs soumis à autorisation restent verrouillés (`champsVerrouilles`).
- Trois axes montés dans `Prototypes/Offre (avec autorisation)/Compositions` (`CompositionsAutorisation.stories.ts`) et paramétrables dans `Prototypes/Offre (avec autorisation)/Écrans` (`OffresAvecAutorisation.stories.ts`) :
  1. Entrée valideur : tranchée le 30/12/2026 (voir le journal). Onglet « À autoriser » dans « Mes offres d'emploi », avec un sélecteur « À traiter / Traitées » ; la vue dédiée « Autorisations » et le filtre « À autoriser par moi » sont retirés, et le réglage `validatorEntry` avec eux.
  2. Poste de décision du valideur (`validatorWorkspace`) : saisie des 3 références réservées au valideur (`Code poste`, `Groupe RIFSEEP`, `Cycle de travail`) directement dans l'onglet Autorisation sous les champs examinés (`integrated`), face au lien de renvoi vers l'onglet Annonce (`linked`). Angles droits DSFR restaurés sur les cadres d'`OngletAutorisation.vue`.
  3. Lisibilité des champs verrouillés côté rédacteur (`authorizationMark` + `placement`) : bandeau unique et icône cadenas discrète sans pastille répétée (`lock-only`), étape dédiée « Le recrutement à autoriser » (`en_tete`), ou mention grise par champ (`mention`).

## Archives (17/12/2026)

États figés sur `origin` avant la convergence en dossier unique :
- `archive/proto-creation-offre-2026-12-17` (`d96033ce9`) : état complet de `proto/creation-offre` (incluant les anciens dossiers `creation-offre/`, `offre-sans-autorisation/`, `offre-avec-autorisation/`, `evaluation-candidats/`, `refus-candidature/`, `superviseurs-organismes/`, `cloture-recrutement/`, `filtres-candidatures/`).
- `archive/proto-offre-champ-commun-2026-12-17` (`d87825b46`) : passe d'harmonisation DSFR et compositions isolées.
- `archive/proto-offre-formulaires-essai-2026-12-17` (`4b1744038`) : essai du format déclaratif `@shallowred/formulaires-schema` + JSON Forms.
- `archive/proto-offre-survey-kit-2026-12-17` (`7bad72882`) : prototype de moteur déclaratif JSON sans dépendance.

Sujets hors création d'offres extraits sur leurs branches dédiées depuis `origin/main` :
- `proto/cloture-recrutement` (ticket #2455) ;
- `proto/filtres-candidatures` (ticket #2824).

## Stories exposées dans ce dossier

- `Prototypes/Offre (sans autorisation)/Compositions` (`prototypes-offre-compositions`) : 6 briques isolées manipulables via Controls Storybook (`EtapesFormulaire`, `NiveauxCompetences`, `LargeursChamps`, `BarreActionsAutosave`, `SectionLectureOffre`, `LieuxExercice`).
- `Prototypes/Offre (sans autorisation)/Écrans` (`prototypes-offre-ecrans`) : 6 écrans assemblés du parcours sans autorisation (`ListeOffres`, `FormulaireBrouillon`, `FormulaireEnvironnement`, `FormulaireMode`, `ApercuPublication`, `PageOffre`).
- `Prototypes/Offre (sans autorisation)/Référence US (liens issues)` (`prototypes-offre-mvp`) : 15 stories conservées pour la compatibilité des liens directs dans les issues GitHub ouvertes (#2455, #2929 à #3029), branchées sur le code harmonisé (`withAuthorization = false`).
- `Prototypes/Offre (avec autorisation)/Compositions` (`prototypes-offre-autorisation-compositions`) : 3 pistes isolées manipulables via Controls Storybook (`EntreeValideur`, `PosteDecisionValideur`, `SocleVerrouilleRedacteur`).
- `Prototypes/Offre (avec autorisation)/Écrans` (`prototypes-offre-autorisation`) : 10 écrans assemblés du parcours avec circuit d'autorisation, côtés demandeur et valideur (`Paul Martin`), variantes commutables dans Controls.

## Retours PO sur le parcours avec autorisation (16/12/2026)

1. Carte « N demande(s) d'autorisation à vérifier » en premier dans « À faire » ; toutes les cartes sur une ligne quand la largeur le permet.
2. Onglet « À autoriser » dans la liste pour les valideurs, avec date d'envoi, auteur et réponses des autres services.
3. Boutons « Vérifier » et « Publier » dans le parcours avec autorisation ; « Vérifier et publier » conservé dans le parcours sans autorisation.
4. Stories « Valideur » connectées en tant que Paul Martin (`connecte`), qui répond aux demandes sans créer ni dupliquer d'offre.
5. Onglet « Autorisation de recrutement » après « Annonce » sur la page d'une offre en brouillon (`OngletAutorisation.vue`) et rappel dans les métadonnées d'en-tête.
6. Verrouillage des seuls champs examinés par les valideurs pendant l'attente (`champsVerrouilles`) ; le demandeur peut compléter le reste de l'annonce.
7. Demande de correction par champ avec commentaire par champ (`ReponseValideur.vue`, `ListeCorrections.vue`) et action « Enregistrer et renvoyer la demande » dans le bloc en édition.
8. « Historique d'activité » présent dans son onglet et retiré du menu « … ».

## Données de démo

Clé de session `csplab-proto-offre-autorisation-v12`. Offres : `OFF-2026-0151` brouillon incomplet, `OFF-2026-0145` demande prête à envoyer, `OFF-2026-0148` en attente (demandée par Camille), `OFF-2026-0160` en attente (demandée par Julien, validée par Paul), `OFF-2026-0153` correction demandée par le budget, `OFF-2026-0158` autorisée et complète, `OFF-2026-0159` autorisée à compléter, `OFF-2026-0140` refusée.

## Journal

### 30/12/2026 (Alice, proposition sur la branche `proto/creation-offre-vues`)

- Une vue par état de l'offre, à l'état de proposition : en préparation sans demande envoyée, l'offre s'ouvre toujours dans le formulaire à étapes (première étape incomplète, sinon « Aperçu et publication ») ; publiée ou demande envoyée (en attente, correction demandée, autorisée, refusée), dans la vue de l'offre (`enFormulaire`, `aiguiller`, `suivi.ts`). « Compléter l'annonce » ouvre le premier bloc à remplir sur place. La publication passe toujours par « Aperçu et publication ». Pas de menu « … » dans le formulaire : Dupliquer et Supprimer le brouillon restent dans la liste « En préparation », ça suffit (Alice). Pas d'historique dans le formulaire.

### 30/12/2026 (Alice, branche `proto/creation-offre-suite`)

- Branche repartie de `origin/proto/creation-offre` (99467d4c6) pendant l'absence de Lucas : les deux commits locaux du 30/12 ne se fusionnaient pas avec la convergence en dossier unique (conflit sur l'ancien `offre-sans-autorisation/NOTES.md`). Ils sont refaits ici ; `proto/creation-offre-sauvegarde-20261230-150623` n'a plus rien à reprendre.
- Remise à jour sur `main` annulée : le build Storybook échoue, `vraie-app/roles.ts` importe `ROLE_LABELS`, qui n'est plus exporté par `features/organismes/constants/organisme.ts`. À reprendre par Lucas.
- « Mes offres d'emploi », recherche (ticket #2938, call du 30/12) : texte d'exemple « Nom d'une offre ou référence ». La recherche porte sur le nom et la référence ; le lieu se cherche seulement dans les filtres.
- Supprimer un brouillon (ticket #3017) : « Supprimer le brouillon » en fin de menu « … », dans la liste et sur la page de l'offre, pour le superviseur et les agents qui rédigent (`peutSupprimer`, `suivi.ts`). Fenêtre de confirmation (suppression définitive), puis retour sur l'onglet « En préparation » avec une notification. Interprétation à confirmer : toute offre jamais publiée (Brouillon ou Prête à publier) ; avec autorisation, seulement avant l'envoi de la demande.
- Suppression en rouge (Alice) : entrée « Supprimer le brouillon » du menu « … » en `destructive` (`CspDropdownMenu`), bouton de confirmation rouge.
- Offres téléversées (ticket #2931, règle de Vincent du 30/12) : modifiables comme les autres si l'organisme utilise l'ATS (ingestion), étiquette « Offre téléversée » conservée. Organisme sans ATS (diffusion) : aussi « Offre téléversée », mais en lecture seule, sans aucune action, avec un encadré qui explique pourquoi et invite à utiliser l'ATS (`verrouillee`, `suivi.ts` ; réglage `organismeAts` d'`AtsApp`). Nouvelles stories : « Offre téléversée (organisme qui utilise l'ATS) », « Offre téléversée (organisme sans ATS) », « Mes offres d'emploi (organisme sans ATS) ». Remise à jour sur `main` de nouveau bloquée par `ROLE_LABELS`.
- Nombre de lignes au-dessus des tableaux (Alice) : « Mes offres d'emploi », la page « Autorisations » (retirée depuis) et « Mes recrutements » l'affichent de nouveau, comme les recrutements de l'application. Le compteur était passé par un emplacement `#status` que `CspTableToolbar` n'a plus ; il passe maintenant par la prop `count`.
- Suivi des demandes côté valideur (commentaire de Marion : une page dédiée ou un système dans l'onglet) : nouvelle option `tab_suivi` de l'entrée valideur, story « 11. Valideur : demandes à traiter et traitées (onglet avec sélecteur) ». Dans l'onglet « À autoriser », un `CspSegmentedControl` « À traiter / Traitées » ; « Traitées » reprend le tableau de la page « Autorisations » (colonne « Votre décision », la plus récente d'abord). L'offre reste aussi dans son onglet habituel. À comparer avec la page dédiée (option `sidebar`).
- Page dédiée « Autorisations » retirée (Alice) : elle séparait les offres et les « offres à valider » dans le menu, et ajoutait un troisième objet à côté des offres et des recrutements. Seul reste l'onglet « À autoriser » avec le sélecteur, qui devient l'option `tab` ; l'option `tab_suivi` disparaît, la story 11 aussi (la story 9 « Valideur : demandes à traiter et traitées » la remplace). `AutorisationsListe.vue` et `ReferencesPosteCell.vue` (colonne « Références poste », propre à cette page) sont supprimés ; l'écran `autorisations` et l'entrée du menu aussi.
- Filtre « À autoriser par moi » retiré aussi (Alice) : l'onglet « À autoriser » avec le sélecteur est la seule entrée du valideur. Le réglage `validatorEntry` (prop d'`AtsApp`, `VALIDATOR_ENTRY` dans `nav.ts`, Controls des stories) n'a plus lieu d'être et disparaît ; la composition « 1. Entrée côté valideur » montre directement l'onglet.
