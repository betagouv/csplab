# Storybook en ligne

Le workflow `storybook_pages.yml` publie le [Storybook](https://storybook.js.org/docs) sur [GitHub Pages](https://docs.github.com/fr/pages) : celui de `main`, et un aperçu par branche ou par PR.

## Dans csplab

- Le [Storybook de `main`](https://pages.csplab.beta.gouv.fr/storybook/main/) est publié à chaque push qui touche le front ou les décisions de design.
- Une PR vers `main` qui touche le front ou les décisions de design a son aperçu dans `storybook/pr/<numéro>/` quand elle a l'étiquette `storybook`. Un commentaire, mis à jour à chaque push, donne le lien et la liste des stories touchées.
- Pour une branche sans PR ou une PR empilée, le workflow est à [lancer à la main](https://docs.github.com/fr/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) : dans Actions, « Storybook Pages », « Run workflow », choisir la branche et garder `branch-preview`. Le résumé de l'exécution donne l'adresse.
- Le [tableau des prototypes](https://pages.csplab.beta.gouv.fr/storybook/prototypes/) recense en quatre colonnes (`En exploration`, `À arbitrer`, `Validé pour le dev`, `Référence`) chaque branche `proto/*` dotée d'un aperçu publié. `.github/scripts/storybook-prototypes-index.mjs` le régénère à chaque publication ou suppression d'aperçu de branche (ou par lancement manuel avec `prototypes-index`) en lisant le fichier `src/web/frontend/src/stories/prototypes/<nom>/NOTES.md` de chaque branche : `Statut :`, `Périmètre actif :` (ou `Périmètre :`), `Options ouvertes :` (affiché dans la colonne `À arbitrer`) et les tickets GitHub cités. Une branche munie d'un `NOTES.md` sans ligne `Statut :` se classe en `En exploration` ; un aperçu sans `NOTES.md` se classe en `Référence`.

L'aperçu est supprimé à la fermeture de la PR ou à la suppression de la branche.
