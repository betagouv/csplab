# Proto « Filtres sur les candidatures »

Périmètre actif : panneau « Filtres » et affichage des filtres actifs (`filtres/`).
Passe en cours : Aucune
Décisions actées : étapes, étiquettes, conversations non lues et date de candidature dans le panneau.
Options ouvertes : filtres actifs, prop `affichage` : `compteur` (stories 1 et 2) ou `tags` (stories 3 et 4).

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
2. **Tags sous la barre** (proposition montée le 17/12/2026, « ne pas trop rallonger le haut de l'écran »). Pour : on voit à
   quoi correspond la vue. Contre : charge la page, surtout en bleu. Réponses de la proposition :
   - une ligne fine (32 px), seulement quand un filtre est actif ;
   - un tag par filtre et non par choix, « Étiquettes : À rappeler +1 » (la liste complète au survol) : quatre tags au plus ;
   - en gris, au lieu du bleu de `CspTag` ; la croix retire le filtre entier, « Réinitialiser » les retire tous.
3. **Dans l'en-tête du tableau.** Pour : gain de place, au bon endroit. Contre : usage moins connu, accessibilité à vérifier,
   pas possible en kanban.

Le ticket demande qu'un filtre actif se voie sans ouvrir le menu (« système de tags »).

## Pas modélisé

Les filtres dans l'adresse de la page (partage du lien).

## Technique

Les vues Kanban et Liste sont celles de l'application : `filtres/filtres.ts` complète ses filtres, dans le proto seulement.

## Besoins design system

- `CspTag` supprimable n'existe qu'en bleu plein : variante grise faite dans `filtres/FiltresActifs.vue`.

## À signaler à Lucas

- Storybook sur https://storybook.csplab.localhost : l'affichage ne se met pas à jour tout seul (la connexion
  `wss://storybook.csplab.localhost:4201` échoue). Il faut recharger la page.
