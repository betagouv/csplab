# Données personnelles et dumps

Le dépôt est public. Le script [`check_personal_data.py`](../../.github/scripts/check_personal_data.py) refuse les fichiers qui ressemblent à un export ou qui contiennent des données personnelles. Il est lancé au commit par [hk](hk.md), et par la CI sur chaque PR.

## Ce qui est refusé

- Les dumps de base, archives, tableurs, CSV, PDF et documents bureautiques, d'après leur extension ou leur contenu.
- Les adresses e-mail, numéros de téléphone, numéros de sécurité sociale et IBAN français.

Le script ne reconnaît ni les noms, ni les adresses postales, ni le contenu des images et des PDF. Il ne lit que la version courante des fichiers, pas les commits intermédiaires d'une branche. La relecture reste donc nécessaire.

## Écrire des données de test

- E-mail : une adresse en `@example.com` ou dans un sous-domaine (`@mairie.example.com`), domaine réservé aux exemples.
- Téléphone : `0102030405`, ou un numéro réservé à la fiction par l'Arcep, par exemple `06 39 98 12 34`.

## En cas d'alerte

Le script donne le fichier, la ligne et le type de donnée, jamais la valeur : les logs de la CI sont publics.

- Faux positif, boîte aux lettres partagée ou fichier de référence sans donnée personnelle : compléter les listes en tête du script. L'équipe `csplab-ops` relit ce changement.
- Donnée réelle pas encore poussée : la retirer du commit.
- Donnée réelle déjà poussée : prévenir tout de suite l'équipe `csplab-ops`. Un nouveau commit ne suffit pas, la donnée reste dans l'historique et sur GitHub.
