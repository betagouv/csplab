# Outil éditorial

Service Django et Wagtail où les agents rédigeront les actualités du site grand public. Il ne sert que son administration : aucune page n'est publiée depuis ce service. L'[ADR-019](../../docs/architecture-decisions/ADR-019-independent-editorial-tool.md) explique pourquoi il est séparé du site.

## En local

`mise run onboard` le prépare avec les autres services. Sur un poste déjà installé :

```bash
mise run setup          # crée env.d/cms, sans toucher aux autres fichiers
mise run cms:superuser  # installe, crée la base cms, migre et crée le compte
mise run cms:dev        # http://localhost:8003/admin/
```

L'adresse et le mot de passe du compte sont dans `env.d/cms`.

`mise run cms:check` lance le lint et les tests de ce seul service. Les tests utilisent leur propre base, `test_cms`. Les images envoyées en local vont dans `media/`, ignoré par git.

## Aperçu d'une actualité

Le gabarit `news/templates/news/preview.html` reprend la page de détail du site, `src/web/presentation/templates/editorial/news_detail.html`. Aucun test ne compare les deux : une PR qui change l'un change aussi l'autre.

## En cas de blocage

« Set the CMS_SECRET_KEY environment variable » : `env.d/cms` manque, `mise run setup` le crée.

Licence MIT (voir [LICENSE](../../LICENSE)).
