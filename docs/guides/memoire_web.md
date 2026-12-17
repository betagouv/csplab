# Mémoire du web au démarrage

Chaque worker gunicorn charge Django, ses URLs et toutes les bibliothèques qu'elles importent. Une bibliothèque lourde importée au chargement d'un module coûte cette mémoire à chaque worker de chaque conteneur, même si elle ne sert qu'à une route : c'est ce qui saturait les conteneurs web en production (#2949).

## Le check `memory-web`

Sur chaque PR qui touche le web, le job `memory-web` de `.github/workflows/web.yml` :

1. mesure la mémoire d'un process web une fois Django et ses URLs chargés, avec les settings de production (médiane de 3 démarrages) ;
2. fait la même mesure sur la branche de base, dans le même runner ;
3. écrit la comparaison dans le résumé du job, avec les packages chargés en plus ou en moins ;
4. échoue si la PR ajoute plus que le seuil.

Le seuil est la variable `MEMORY_THRESHOLD_MB` du job, dans `web.yml`. D'un run à l'autre, la mesure varie d'environ 2 Mo.

En local : `mise run web:memory -- --output /tmp/memoire.json`.

## Corriger une hausse

Le plus souvent, il suffit d'importer la bibliothèque dans la fonction qui s'en sert plutôt qu'en tête du module (avec `# noqa: PLC0415`).

## Accepter une hausse

Si la hausse est justifiée, ou si la mesure se trompe, une personne qui a les droits d'écriture sur le dépôt peut l'accepter en postant dans la PR un commentaire qui commence par `/memoire-acceptee` et le SHA court du dernier commit de la PR (par exemple `/memoire-acceptee 1a2b3c4`), suivi de la raison. Le message d'échec du job donne la commande exacte. L'acceptation ne vaut que pour ce commit : après un nouveau push, il faut en poster une autre si la hausse dépasse toujours le seuil.

Relancez ensuite le job `memory-web` (« Re-run jobs » sur GitHub, ou `gh run rerun <id> --failed`) : le commentaire ne le relance pas. Le job passe alors, et le résumé indique qui a accepté la hausse.
