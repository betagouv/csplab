---
status: proposé
date: 2026-12-03
decision-makers:
  - Amaury Leproux
  - Antoine Augusti
  - Lucas Poulain
  - Thomas Grammatico
  - Vincent Porte
supersedes: DDR-000
---

# ADR-014 : Enregistrer une décision

## Contexte et problème

Comment une personne ou un agent de code peuvent-ils retrouver et comprendre les décisions structurantes du projet, et comment vérifier qu'elles sont appliquées ?

L'équipe prend régulièrement des décisions structurantes pour l'architecture et l'interface utilisateur, qui, implicites ou mal consignées, risquent d'être rediscutées ou contredites.

Un relevé de l'existant à améliorer est consigné dans une [epic dédiée](https://github.com/betagouv/csplab/issues/2529).

## Décision

Un enregistrement de décision consigne un choix significatif et durable, qui reste vrai une fois appliqué. On enregistre les décisions d'architecture et d'interface utilisateur selon le même gabarit et le même cycle de vie.

### En-tête

Un enregistrement de décision commence par un en-tête sous forme de bloc YAML. Ses clés, en anglais, sont les suivantes :

- `status` (obligatoire) : proposé, accepté, déprécié ou remplacé ;
- `date` (obligatoire) : date de la dernière modification de la décision, au format AAAA-MM-JJ ;
- `decision-makers` (obligatoire) : les personnes qui ont pris part à la décision, par leur prénom et leur nom, sans distinction de rôle ;
- `supersedes` et `superseded-by`, `amends` et `amended-by` (facultatifs) : les identifiants des décisions liées, selon le cycle de vie décrit ci-dessous. On écrit chaque lien dans les deux décisions, dans la même PR.

### Sections

On écrit le contexte et les conséquences d'une décision avec l'objectif, non contraignant, qu'une personne non technique de l'équipe comprenne l'effet de la décision sur le produit.

- Contexte et problème : on pose l'enjeu qui demande une décision sous forme de question, puis on écrit les contraintes durables, techniques ou métier, qui pèsent sur la décision, en trois phrases au plus. Une contrainte durable reste vraie une fois la décision appliquée. On écrit le relevé d'un éventuel existant à corriger (fichiers, écarts, comptages) dans une issue référencée : il cesse d'être vrai quand la décision est appliquée.
- Décision : on écrit la règle que l'équipe applique.
- Options considérées : on liste les options réellement envisagées pendant la rédaction ou la revue de la décision, avec la raison pour laquelle on a écarté chacune. On omet la section quand on a envisagé une seule option.
- Conséquences : on écrit les caractéristiques que la décision améliore ou dégrade dans le système, puis ce qu'elle impose à l'équipe.
- Confirmation : on nomme les mécanismes qui vérifient que la décision est appliquée : une règle d'analyse statique du code, un test, le relecteur d'une PR ; ainsi que le mode de contrôle associé (en erreur, en avertissement, à la main).
- Questions ouvertes : on écrit ce que l'équipe doit encore trancher, uniquement si c'est pertinent.

### Cycle de vie

- On propose une décision dans une PR, seule ou avec le code qui l'applique.
- Les personnes nommées dans `decision-makers` relisent la PR, et on cherche l'approbation de chacune avant la fusion.
- La décision passe à « accepté » quand la PR est fusionnée et qu'aucune question ne reste ouverte.
- Pour modifier une décision acceptée, on compare le changement apporté à la règle de la section « Décision » :
  - si la règle reste identique, on modifie le fichier (la façon d'appliquer la règle, les conséquences, le contrôle, un lien) et on met à jour sa date ;
  - si on ajoute ou retire un cas, une exception, et que le reste de la règle reste valable, on écrit une nouvelle décision, avec une clé `amends` dans son en-tête, et une clé `amended-by` sur l'ancienne, qui garde son statut « accepté » ;
  - si on répond autrement à la question de la décision, on en écrit une nouvelle, avec une clé `supersedes` dans son en-tête, et une clé `superseded-by` sur l'ancienne, qui passe au statut « remplacé » quand la nouvelle est acceptée ;
  - si la question de la décision est sans objet, on passe la décision au statut « déprécié ».
- Quand une décision devient obsolète, on garde par défaut son fichier, son numéro et son texte.
- Quand son texte est susceptible d'induire en erreur une personne ou un agent, on réduit le fichier à son en-tête, on peut retrouver son texte dans l'historique git.

## Options considérées

1. Un format par série, telles qu'elles existent dans le repo en novembre 2026.
2. Un en-tête, des sections et un cycle de vie communs aux deux séries, propres au projet. C'est l'option retenue.
3. Pour le cycle de vie, garder toujours en entier le texte d'une décision remplacée, comme le conseillent [Michael Nygard](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) et [Martin Fowler](https://martinfowler.com/bliki/ArchitectureDecisionRecord.html) : on relit ses raisons sur place, mais un agent de code qui cherche dans le dossier lit aussi le texte des premières décisions, écrites avant ce format.
4. Pour le cycle de vie, réduire toujours une décision remplacée à son en-tête : aucun agent ne lit de texte périmé, mais on perd sur place les raisons d'une décision bien écrite.

## Conséquences

- Une personne qui arrive ou un agent de code lit dans l'en-tête d'une décision son statut, les personnes qui l'ont prise et les décisions qui la remplacent ou l'amendent.
- Le dossier des ADR et celui des décisions de design contiennent le texte des décisions en vigueur, celui des décisions remplacées qui reste juste, et l'en-tête des autres.
- Cette ADR remplace la décision de design [« Pourquoi des DDR »](../../src/web/frontend/src/stories/ddr/content/ddr-000-pourquoi-des-ddr.md) : on écrit les décisions de design dans le format décrit ici.
- On lit moins vite certaines raisons passées : le relevé qui a motivé une décision est dans une issue sur GitHub, et le texte d'une décision réduite à son en-tête dans l'historique git.
- L'auteur d'une décision écrit un en-tête complet, et le lien dans la décision liée.
- On réécrit les ADR et les décisions de design existantes dans ce format, selon les issues de l'[epic de la documentation](https://github.com/betagouv/csplab/issues/2529).

## Confirmation

La CI vérifie par `mise run check` l'en-tête de chaque décision et la présence de chaque lien dans les deux décisions, en erreur. Ce test est décrit dans [son issue](https://github.com/betagouv/csplab/issues/2531). Le relecteur d'une PR vérifie les sections à la main.

## Questions ouvertes

- Quels choix méritent une ADR ? L'équipe en décide en discussion synchrone.
