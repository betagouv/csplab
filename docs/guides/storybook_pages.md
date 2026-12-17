# Storybook en ligne

Le workflow `storybook_pages.yml` publie le [Storybook](https://storybook.js.org/docs) sur [GitHub Pages](https://docs.github.com/fr/pages) : celui de `main`, et un aperçu par branche ou par PR.

## Dans csplab

- Le [Storybook de `main`](https://pages.csplab.beta.gouv.fr/storybook/main/) est publié à chaque push qui touche le front ou les décisions de design.
- Une PR vers `main` qui touche le front ou les décisions de design a son aperçu dans `storybook/pr/<numéro>/` quand elle a l'étiquette `storybook`. Un commentaire, mis à jour à chaque push, donne le lien et la liste des stories touchées.
- Pour une branche sans PR ou une PR empilée, le workflow est à [lancer à la main](https://docs.github.com/fr/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) : dans Actions, « Storybook Pages », « Run workflow », choisir la branche et garder `branch-preview`. Le résumé de l'exécution donne l'adresse.

L'aperçu est supprimé à la fermeture de la PR ou à la suppression de la branche.
