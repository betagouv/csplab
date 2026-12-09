# Styles des pages Django

Les pages rendues par Django ont leurs styles en [Sass](https://sass-lang.com/documentation/), à côté de ceux du DSFR que charge [django-dsfr](https://numerique-gouv.github.io/django-dsfr/). Le [guide de style](../conventions/scss_style_guide.md) donne les règles d'écriture.

## Dans csplab

- Les sources sont dans `src/web/presentation/assets/styles/`, avec `main.scss` pour point d'entrée. Sass les compile dans `presentation/static/css/main.css`, que git ignore.
- La [tâche mise](mise.md) `mise run web:dev:cv` lance Django, recompile les styles à chaque changement et recharge le navigateur, avec [django-browser-reload](https://github.com/adamchainz/django-browser-reload).
- `mise run web:build:styles` compile une seule fois. Les tâches qui servent les pages Django la lancent d'abord.
