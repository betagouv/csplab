# ATS en HTTPS sur un nom local

[portless](https://portless.sh/) sert l'ATS sur `https://csplab.localhost` et donne une adresse à chaque worktree : plusieurs branches tournent en même temps, sans conflit de port entre leurs serveurs. Il est facultatif : par défaut, l'ATS est sur http://localhost:8000/ats/.

## Activer portless

1. Créer à la racine du dépôt le fichier `.miserc.local.toml`, ignoré par git, qui active l'[environnement mise](https://mise.jdx.dev/configuration/environments.html) `portless` :

   ```toml
   env = ["portless"]
   ```

2. Installer portless, puis son proxy :

   ```bash
   mise install
   mise x -- portless service install
   ```

La dernière commande demande le mot de passe de la session, pour utiliser le port 443. Le proxy démarre ensuite avec la machine. Au premier démarrage, portless ajoute son certificat au trousseau.

Pour un simple essai, `MISE_ENV=portless` devant chaque commande remplace le fichier, et `portless proxy start` remplace `portless service install` : le proxy tourne jusqu'à l'arrêt de la machine.

## Dans csplab

- `mise run dev` sert l'ATS sur `https://csplab.localhost/ats/`, et Vite sur `https://vite.csplab.localhost`.
- `mise run storybook` sert Storybook sur `https://storybook.csplab.localhost`.
- Dans un worktree, la fin du nom de la branche précède l'adresse : `https://filtre-offres.csplab.localhost` pour `fix/filtre-offres`. Les [services Docker](local_services.md#dans-un-worktree) demandent une préparation, et `.miserc.local.toml` est à copier dans un worktree situé hors du dépôt.
- `mise x -- portless list` affiche les adresses actives.

Relancer une tâche arrête le serveur qui occupe déjà son adresse, par exemple celui d'un agent de code.

## En cas de blocage

- Proxy arrêté après une mise à jour de Node : relancer `mise x -- portless service install`, car le service garde le chemin de l'ancienne version.
- Serveur lancé sans portless : une tâche `dev` ou `storybook` de `mise.local.toml` remplace celle du dépôt. La supprimer.
- Adresse introuvable dans Safari : `mise x -- portless hosts sync`.
- Autre problème : `mise x -- portless doctor` contrôle le proxy, les adresses et le certificat.

## Avec un autre proxy

Caddy, Traefik ou Valet conviennent aussi. Le proxy dirige `csplab.localhost` vers le port 8000 et `vite.csplab.localhost` vers le port 5173, et `env.d/web` contient ces adresses :

```
WEB_VITE_DEV_ORIGIN=https://vite.csplab.localhost
WEB_CSRF_TRUSTED_ORIGINS=https://csplab.localhost
```

- Le proxy transmet l'en-tête `X-Forwarded-Proto`, par lequel Django [reconnaît une requête HTTPS](https://docs.djangoproject.com/fr/6.0/ref/settings/#secure-proxy-ssl-header).
- Pour un nom hors de `.localhost`, comme `csplab.test`, `WEB_ATS_ORIGIN` donne à Vite l'adresse de la page.
- Django et Vite écoutent sur `HOST` et `PORT` quand le proxy fournit ces variables. Un `PORT` écrit dans `env.d/web` remplace celui d'un proxy qui lance `mise run`, et donne le même port aux deux serveurs : le supprimer.
