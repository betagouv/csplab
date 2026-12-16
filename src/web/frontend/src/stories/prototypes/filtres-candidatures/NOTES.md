# Proto « Filtres sur les candidatures »

Ticket betagouv/csplab#2824. Isolé pour le joindre au ticket (Alice, 16/12/2026). Ce dossier est une **copie** du proto
« Clôture d'un recrutement », lui-même tiré de « Offres sans autorisation ». Le cœur du sujet est dans `filtres/`.

## Panneau « Filtres »

Les mêmes filtres en kanban et en liste. On fait défiler la liste des filtres ; « Réinitialiser » et « Appliquer les
filtres » restent visibles en bas (dans l'application, ils sont à la fin de la liste).

- **Étapes de recrutement** (déjà dans l'application), **Étiquettes** : cases à cocher. Plusieurs cases d'un même filtre :
  la candidature correspond dès qu'elle en a une.
- **Étiquettes** : seulement celles présentes dans le recrutement.
- **Conversations non lues** : une case.
- **Date de candidature** : toutes les dates, 7 ou 30 derniers jours, ou une période (« Du », « Au », l'une des deux suffit).
- Les filtres se cumulent entre eux et avec la recherche.

## Règles du ticket reprises

- Kanban : les colonnes restent affichées, même vides, aussi avec le filtre par étape (l'application les masque).
- Compteurs de colonnes et « N candidatures » : les candidatures affichées.
- Aucun résultat : « Aucune candidature ne correspond à vos filtres. » et « Réinitialiser les filtres ».
- Panneau d'une candidature : précédent / suivant parmi les candidatures affichées.

## À décider : l'affichage des filtres actifs (Alice, 16/12/2026)

En attendant, celui d'aujourd'hui : « Filtres (2) », le nombre de filtres utilisés.

1. **« Filtres (2) » seul.** Pour : aucune place prise. Contre : il faut rouvrir le panneau pour savoir ce qui est filtré.
2. **Étiquettes sous la barre**, comme dans « Mes offres d'emploi ». Pour : on voit à quoi correspond la vue. Contre : charge
   la page, surtout en bleu.
3. **Dans l'en-tête du tableau.** Pour : gain de place, au bon endroit. Contre : usage moins connu, accessibilité à vérifier,
   pas possible en kanban.

Le ticket demande qu'un filtre actif se voie sans ouvrir le menu (« système de tags »).

## Pas modélisé

Les filtres dans l'adresse de la page (partage du lien).

## Technique

Les vues Kanban et Liste sont celles de l'application : `filtres/filtres.ts` complète ses filtres, dans le proto seulement.
