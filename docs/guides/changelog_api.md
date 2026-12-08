# Changelog de l'API publique

Chaque changement de l'API publique est décrit dans son propre fichier, appelé fragment. Les partenaires le lisent sur la [page du changelog](https://csplab.beta.gouv.fr/pages/changelog_api), dans la documentation de l'API, en Markdown, en JSON ou par un flux Atom. Deux PR peuvent ajouter un changement sans conflit.

## Ajouter un changement

Créer un fichier Markdown dans `src/web/presentation/static/api/changelog_api.d/` :

```markdown
---
titre: "Offres : une offre dont la région est incohérente est rejetée"
type: non_retrocompatible   # ou ajoute, modifie, corrige, retire
date: 2026-10-27
pr: 2085
liens:                      # facultatif
  - https://github.com/betagouv/csplab/issues/2072
---

`POST /api/v1/offres/creer_modifier` : une offre dont […] est rejetée.

### Compatibilité

Renseignez dans `region` […]
```

- Le titre commence par la ressource concernée, suivie de ` : `, et dit ce qui change en 80 caractères au plus. Un nom de champ y est entre backticks, et les routes sont citées dans le corps.
- Le corps cite chaque route concernée entre backticks, avec sa méthode, comme dans le schéma. Le filtre par route de la page en dépend.
- Un fragment a un seul type : une PR qui ajoute un champ et en modifie un autre ajoute deux fragments.
- Le nom d'un fragment publié est définitif : les liens vers ce changement l'utilisent.

## Avant la fusion

Juste avant de mettre la PR dans la [file de fusion](https://docs.github.com/fr/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue), la [tâche mise](mise.md) `mise run web:changelog-api:dater` met la date du jour dans les fragments de la branche. Le résultat est à commiter.

`mise run web:lint:changelog-api -- --base origin/main --pr <numéro>` lance en local les contrôles de la CI.

## En cas de blocage

- Date refusée dans la file de fusion : elle a plus de trois jours, ou elle est dans le futur. Relancer `mise run web:changelog-api:dater`.
- Route absente de `schema.yaml` : corriger la route citée, ou [régénérer le schéma](updating_API_schema.md). Pour une route supprimée, employer le type `retire`.
- Fragments déjà publiés à reprendre avec leur date : l'étiquette `changelog-api-migration` limite le contrôle de la PR au format.
- Seuil de 300 changements atteint : la page les affiche tous et devient trop lourde. La découper par année ou replier les mois, en gardant les liens vers les anciens changements.
