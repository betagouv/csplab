# hk

[hk](https://hk.jdx.dev/) lance les hooks git et les contrôles de fichiers. Tout est déclaré une seule fois, dans [`hk.pkl`](https://hk.jdx.dev/configuration.html), pour le commit, la ligne de commande et la CI. hk corrige automatiquement les espaces en fin de ligne et le saut de ligne final.

## Dans csplab

- Au commit, hk contrôle les fichiers indexés, et [commitizen](commitizen.md) le message.
- Au commit aussi, hk vérifie l'absence de [données personnelles et de dumps](personal_data.md) dans tout le dépôt.
- Des [tâches mise](mise.md) appellent hk : `mise run lint:files` contrôle tous les fichiers, comme la CI, `mise run lint:fix` les corrige, et `mise run git-hooks` installe les hooks.

## En cas de blocage

- Commit arrêté parce qu'un fichier a changé pendant le contrôle, par exemple à cause d'un serveur de développement : hk affiche la commande `git restore` qui récupère la version mise de côté. Le commit est ensuite à refaire.
- Commit à faire sans les contrôles, sur une branche de travail : [`HK=0 git commit`](https://hk.jdx.dev/environment_variables.html#hk). La CI contrôle ensuite les fichiers.
