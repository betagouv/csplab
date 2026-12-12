# pnpm

[pnpm](https://pnpm.io/fr/) installe les dépendances JavaScript. `package.json` déclare tous les paquets que le code importe, et chaque paquet est stocké une seule fois par machine : l'installation est rapide, et chaque copie du dépôt prend peu de place.

## Dans csplab

- `src/web` est un seul paquet, commun au front de l'ATS et à l'espace candidat : un lockfile, un `node_modules`, une configuration ESLint.
- La [tâche mise](mise.md) `mise run web:install:js` appelle `pnpm install`. Les autres commandes pnpm sont à lancer depuis `src/web`.
- Le champ `packageManager` de `src/web/package.json` fixe la version de pnpm, en local, dans la CI et sur [Scalingo](scalingo.md).
- `bin/upgrade-deps` met à jour le lockfile, avec ceux de [uv](uv.md).

## En cas de blocage

- Script d'installation d'une dépendance ignoré : pnpm les bloque par défaut, par sécurité. [`pnpm approve-builds <paquet>`](https://pnpm.io/fr/cli/approve-builds) autorise celui d'un paquet.
