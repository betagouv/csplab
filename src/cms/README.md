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

## Export vers le stockage

À chaque publication, retrait ou suppression, `news/export.py` remet le stockage dans l'état des actualités en ligne. Le format et l'ordre des écritures sont ceux du [contrat](../../libs/referentiel/README.md#contrat-des-actualités).

- Un échec ne bloque pas la publication. Il est dans les logs, sous « News export failed ».
- `mise run cms:manage -- export_news` refait l'export. Il efface aussi les images inutilisées, si rien n'a changé depuis une heure.
- Sans les variables `CMS_EDITORIAL_S3_*`, rien n'est exporté.
- En local, l'outil écrit dans l'espace RustFS de `mise run web:news:examples` : publier retire donc les exemples.

## Aperçu d'une actualité

Le gabarit `news/templates/news/preview.html` reprend la page de détail du site, `src/web/presentation/templates/editorial/news_detail.html`. Aucun test ne compare les deux : une PR qui change l'un change aussi l'autre.

## En cas de blocage

« Set the CMS_SECRET_KEY environment variable » : `env.d/cms` manque, `mise run setup` le crée.

Licence MIT (voir [LICENSE](../../LICENSE)).
