# Tests d'accessibilité

[axe](https://github.com/dequelabs/axe-core) contrôle l'accessibilité des pages dans un vrai navigateur, piloté par [Playwright](https://playwright.dev/python/docs/test-runners). Chaque violation est signalée avec la règle et l'élément en cause.

## Dans csplab

- La [tâche mise](mise.md) `mise run web:test:a11y` lance tous les tests d'accessibilité. Avec `-- --headed`, le navigateur est visible.
- `mise run web:test:a11y -- tests/presentation/ats` lance ceux de l'ATS. La CI les lance sur chaque PR qui touche le web, et leur échec bloque la fusion ([ADR-018](../architecture-decisions/ADR-018-blocking-accessibility-tests.md)).
- `assert_no_axe_violations(page)`, dans `tests/utils/axe.py`, applique les règles WCAG 2.1 A et AA, et quelques bonnes pratiques d'axe, comme l'ordre des titres.

Une nouvelle page ou un nouveau dialogue de l'ATS demande un cas dans `test_ats_a11y.py`. La fixture `superviseur_page` y donne une page connectée, avec le jeu de démonstration.

## Rapport hebdomadaire

Chaque lundi, le workflow « Web accessibility report » contrôle les mêmes pages avec toutes les règles par défaut d'axe. Son résumé liste les violations et les points à vérifier à la main, et un message dans le salon Tchap de l'équipe y renvoie. Pour produire ce rapport en local :

```bash
AXE_REPORT_PATH=$PWD/axe-report.md mise run web:test:a11y
```

## En cas de blocage

- Navigateur absent : `mise run web:install:playwright`.
- Rapport local en double : chaque lancement ajoute le sien à la fin du fichier. Supprimer `axe-report.md` avant de relancer.
