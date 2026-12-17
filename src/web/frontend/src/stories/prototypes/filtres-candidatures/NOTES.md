# Proto « Filtres sur les candidatures »

Périmètre actif : panneau « Filtres » et affichage des filtres actifs, dans `../offre-sans-autorisation/filtres/` (un seul code pour les deux prototypes).
Passe en cours : Aucune
Décisions actées : étapes, étiquettes, conversations non lues et date de candidature dans le panneau ; filtres actifs en tags sous la barre, bouton « Filtres » sans nombre ; tags gris ; étiquettes en liste déroulante avec recherche dans le panneau (Alice, 17/12/2026).
Options ouvertes : aucune.

Ticket betagouv/csplab#2824. Isolé pour le joindre au ticket (Alice, 16/12/2026). Ce dossier est une **copie** du proto
« Clôture d'un recrutement », lui-même tiré de « Offres sans autorisation ». Le cœur du sujet est dans
`../offre-sans-autorisation/filtres/`.

## Panneau « Filtres »

Les mêmes filtres en kanban et en liste. On fait défiler la liste des filtres ; « Réinitialiser » et « Appliquer les
filtres » restent visibles en bas (dans l'application, ils sont à la fin de la liste).

- **Étapes de recrutement** (déjà dans l'application) : cases à cocher.
- **Étiquettes** : liste déroulante avec recherche, pour que le panneau ne s'allonge pas quand il y en a beaucoup (Alice,
  17/12/2026). Les étiquettes choisies s'affichent dessous avec leur couleur, une croix les retire une à une. Seules celles
  présentes dans le recrutement sont proposées. 16 étiquettes dans la démo, pour juger une longue liste.
- Plusieurs choix d'un même filtre : la candidature correspond dès qu'elle en a un.
- **Conversations** : une case, « Non lues ».
- **Date de candidature** : toutes les dates, 7 ou 30 derniers jours, ou une période (« Du », « Au », l'une des deux suffit).
- Les filtres se cumulent entre eux et avec la recherche.

## Règles du ticket reprises

- Kanban : les colonnes restent affichées, même vides, aussi avec le filtre par étape (l'application les masque).
- Compteurs de colonnes et « N candidatures » : les candidatures affichées.
- Aucun résultat : « Aucune candidature ne correspond à vos filtres. » et « Réinitialiser les filtres ».
- Panneau d'une candidature : précédent / suivant parmi les candidatures affichées.

## Affichage des filtres actifs : option 2 retenue (Alice, 17/12/2026)

Le bouton reste « Filtres », sans nombre : les tags le disent déjà. Les trois options étudiées :

1. **« Filtres (2) » seul.** Pour : aucune place prise. Contre : il faut rouvrir le panneau pour savoir ce qui est filtré.
2. **Tags sous la barre** (proposition montée le 17/12/2026, « ne pas trop rallonger le haut de l'écran »). Pour : on voit à
   quoi correspond la vue. Contre : charge la page, surtout en bleu. Réponses de la proposition :
   - une ligne fine (environ 38 px), seulement quand un filtre est actif ;
   - un tag par filtre et non par choix, « Étiquettes : À rappeler +1 » (la liste complète au survol) : quatre tags au plus ;
   - en gris, au lieu du bleu de `CspTag` ; la croix retire le filtre entier, « Réinitialiser » les retire tous.
3. **Dans l'en-tête du tableau.** Pour : gain de place, au bon endroit. Contre : usage moins connu, accessibilité à vérifier,
   pas possible en kanban.

Le ticket demande qu'un filtre actif se voie sans ouvrir le menu (« système de tags »).

## Pas modélisé

Les filtres dans l'adresse de la page (partage du lien).

## Technique

Les vues Kanban et Liste sont celles de l'application : `filtres.ts` complète ses filtres, dans le proto seulement.

## Composants : ce qui existe, ce qui est à ajouter (Alice, 17/12/2026 : rester sobre)

- Pas de nouveau composant de tag : `CspTag`, variante `dismissible`, taille `sm`, comme dans « Mes offres d'emploi ».
- **Un écart de style**, confirmé par Alice le 17/12/2026 : fond gris au lieu du bleu (`filtres/FiltresActifs.vue`). À intégrer comme variante de couleur de
  `CspTag`.
- Étiquettes du panneau : `CspCombobox` et `TagList` (`features/tags`), tels quels, assemblés dans `filtres/ChoixEtiquettes.vue`.
- Panneau : `CspDrawer`, `CspCheckboxGroup`, `CspSelect`, `CspButton`, tels quels. Seul écart avec `CspFiltersDrawer` : les
  boutons sont dans le pied du panneau.
- **Manque** : pas de champ date avec calendrier dans le design system. La période utilise le `ChampDate` du prototype de
  création d'offre. Sans lui, garder seulement « 7 » et « 30 derniers jours ».

## À signaler à Lucas

- Storybook sur https://storybook.csplab.localhost : l'affichage ne se met pas à jour tout seul (la connexion
  `wss://storybook.csplab.localhost:4201` échoue). Il faut recharger la page.
