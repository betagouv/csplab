---
status: accepté
date: 2026-12-16
decision-makers:
  - Amaury Leproux
  - Antoine Augusti
  - Lucas Poulain
  - Thomas Grammatico
  - Vincent Porte
---

# ADR-015 : Ranger chaque document selon sa nature

## Contexte et problème

Dans quel fichier une personne, un agent de code, cherchent-ils une règle ferme, un mode d'emploi, un conseil de rédaction ou la raison d'un choix ? Le dépôt s'appuie sur des décisions, des conventions, des guides et des concepts métiers, qui, implicites ou mal renseignés, risquent de produire des ralentissements, des erreurs, des incompréhensions, des redondances, des contradictions.

Un relevé de l'existant à améliorer est consigné dans une [epic dédiée](https://github.com/betagouv/csplab/issues/2529).

## Décision

Dans `docs/`, on range chaque document dans un des cinq dossiers suivants, d'après sa nature :

- `docs/architecture-decisions/` : les ADR, pour les décisions d'architecture, les choix d'outils que l'équipe juge significatifs et les contrats d'API, au format de l'[ADR-014](ADR-014-recording-decisions.md) ;
- `docs/user-interface-decisions/` : les UIDR (User Interface Decision Records), pour les décisions d'interface utilisateur : l'interaction, la composition visuelle, le sens d'un élément graphique ou l'ergonomie, au même format ;
- `docs/conventions/` : les règles qu'on applique en écrivant le code ;
- `docs/guides/` : le mode d'emploi ou la référence d'un outil, d'une opération ou de l'API, qui en détaille les opérations utiles dans le contexte du dépôt. Un outil que l'équipe juge architecturalement significatif peut donner lieu à une ADR qui en détaille les raisons et implications.
- `docs/domain/` : les documents qui éclairent sur les éléments du domaine dont on se sert en écrivant le code.

Quelques exceptions :

- On laisse à leur place le sous-module `docs/dat` et les exports de `docs/notebook/`.
- On laisse les documents que l'application publie là où ils servent, comme le guide et le changelog de l'API publique dans `src/web/presentation/static/api/`.
- On consigne les processus de contribution de l'équipe au dépôt dans `CONTRIBUTING.md`, à sa racine.

## Options considérées

1. Une liste à plat de `docs/`, avec un index où on écrit la nature de chaque document : on garde les liens du dépôt en novembre 2026, et on ouvre l'index pour connaître la nature d'un document.
2. Un dossier par nature. C'est l'option retenue.
3. Une troisième série de décisions pour les choix d'outils : on reconnaît la nature d'une décision à son dossier, et l'équipe suit trois numérotations.
4. Les décisions de design dans le dossier des stories, `src/web/frontend/src/stories/ddr/` : le Storybook les lit sans fichier intermédiaire, mais elles restent à l'écart des autres documents, et l'espace candidat ou le portail de contenus les réutiliseraient difficilement.
5. Deux dossiers `docs/ADR` et `docs/DDR` : des noms courts, mais des sigles, dont DDR, propre au projet.
6. Un dossier `docs/decisions/` et deux sous-dossiers, `architecture` et `design-system` : les décisions sont rangées un niveau plus bas que les autres documents, et le nom `design-system` réduit les décisions d'interface aux composants du kit.

## Conséquences

- Une personne ou un agent de code reconnaît la nature d'un document à son dossier.
- Pour un outil qui a une ADR, on lit les raisons du choix dans l'ADR et le mode d'emploi dans le guide.
- L'auteur d'un document choisit son dossier, et scinde un document qui mêle deux natures.
- Quand la nature d'un document change, on le déplace et on reprend les liens du dépôt qui y mènent. Les liens écrits dans les PR fusionnées et hors du dépôt cessent de fonctionner.

## Confirmation

La CI vérifie par `mise run check` que chaque document de `docs/` est dans un des cinq dossiers, hors du sous-module `docs/dat` et des exports de `docs/notebook/`, en erreur. Le relecteur d'une PR vérifie à la main la nature du document. Le déplacement des documents et ce test sont décrits dans [leur issue](https://github.com/betagouv/csplab/issues/2818).
