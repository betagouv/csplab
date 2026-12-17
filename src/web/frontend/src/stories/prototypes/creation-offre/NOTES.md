# Proto « Création d'offres »

Périmètre actif : dossier unique `src/web/frontend/src/stories/prototypes/creation-offre/` sur la branche `proto/creation-offre`, regroupant le parcours sans autorisation (lot de janvier, stories `prototypes-offre-mvp`, `prototypes-offre-compositions`, `prototypes-offre-ecrans`) et le parcours avec autorisation (`prototypes-offre-autorisation`).
Passe en cours : aucune (convergence et archivage effectués le 17/12/2026).
Décisions actées : cadre de champ commun (`ChampSimple`), barre d'erreur dans la marge (PR #2924 fusionnée sur `main`), mise en page DSFR en trois zones, barre d'actions fixe en bas, compétences sur une colonne avec `CspSegmentedControl`, texte d'aide du champ « Adresse » à l'étape 4 (retour Alice sur #2972, critère 4 de #2961), refonte PO du parcours avec autorisation (onglet Autorisation, verrouillage du seul socle, correction par champ, onglet « À autoriser »).
Options ouvertes : suivi latéral des étapes (`compact-numbered`, `compact-stacked` avec précision sous le titre, `alice-2ter`, `detailed`), disposition des champs courts (une colonne calibrée ou paires ponctuelles), libellés avec enregistrement automatique (`Continuer / Fermer` ou `Enregistrer et continuer / quitter`), encadrement des sections de lecture (`cards` sans arrondi ou filets), maintien ou retrait de la fenêtre des champs obligatoires (#2940, confirmation attendue de Marion), et exploration UX du parcours avec autorisation (point PO du 17/12/2026 ci-dessous).

## Point produit sur l'autorisation (17/12/2026)

Synthèse de la présentation du 17/12/2026 (Hex `1797517785246-18841`) :
- L'autorisation est une contrainte ajoutée au cycle de vie de l'offre (pas un formulaire séparé qui duplique les champs), paramétrable au niveau de l'organisme avec des valideurs nominatifs.
- Fréquence attendue : quelques demandes par jour dans un organisme mature (SPM), jusqu'à une dizaine par jour dans un ministère à services déconcentrés (ministères sociaux).
- Une fois l'autorisation accordée (y compris offre en ligne), les données du socle sont verrouillées pour éviter des boucles infinies.
- Pistes à explorer en variantes `Compositions` et `Écrans` : vue dédiée « Autorisations » dans la barre latérale (pour un valideur qui traite ses demandes par lot) face à l'onglet « À autoriser » ou au filtre dans « En préparation » ; lisibilité côté valideur (socle examiné, 3 champs réservés au valideur, 3 décisions) ; distinction claire côté rédacteur entre champs du socle verrouillés et annonce modifiable, sans multiplier les badges dans le formulaire.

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

- `Prototypes/Offre (sans autorisation)/Compositions` (`prototypes-offre-compositions`) : briques isolées manipulables via Controls Storybook (`EtapesFormulaire`, `NiveauxCompetences`, `LargeursChamps`, `BarreActionsAutosave`, `SectionLectureOffre`, `LieuxExercice`).
- `Prototypes/Offre (sans autorisation)/Écrans` (`prototypes-offre-ecrans`) : parcours sans autorisation assemblé (`ListeOffres`, `FormulaireBrouillon`, `FormulaireEnvironnement`, `FormulaireMode`, `ApercuPublication`, `PageOffre`).
- `Prototypes/Offres sans autorisation (MVP)` (`prototypes-offre-mvp`) : ensemble des identifiants de stories référencés par les User Stories #2929 à #3014, branchés sur le code harmonisé (`withAuthorization = false`).
- `Prototypes/Offres avec autorisation` (`prototypes-offre-autorisation`) : parcours avec circuit d'autorisation (`withAuthorization = true`), côtés demandeur et valideur (`Paul Martin`), incluant les retours PO du 16/12/2026.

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

Clé de session `csplab-proto-offre-autorisation-v12`. Offres : `OFF-2026-0151` brouillon incomplet, `OFF-2026-0145` socle rempli, `OFF-2026-0148` en attente (demandée par Camille), `OFF-2026-0160` en attente (demandée par Julien, validée par Paul), `OFF-2026-0153` correction demandée par le budget, `OFF-2026-0158` autorisée et complète, `OFF-2026-0159` autorisée à compléter, `OFF-2026-0140` refusée.
