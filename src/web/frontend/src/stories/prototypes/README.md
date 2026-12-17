# Prototyper par niveaux de composition

Les prototypes de ce dossier suivent la grille de niveaux définie dans [DDR-001](../../../../../../docs/user-interface-decisions/DDR-001-composition-levels.md) (Fondations, Éléments, Compositions, Écrans). L'objectif est de comparer et valider chaque niveau séparément dans Storybook avant d'assembler un parcours complet.

## Règles de découpage

- Réutiliser les éléments existants du kit (`CspButton`, `CspSegmentedControl`, `CspDrawer`, `CspCallout`) avant de créer un composant local. Un écart visuel sur un élément du kit se discute au niveau du kit.
- Publier chaque bloc structurant en story isolée sous `Prototypes/<Domaine>/Compositions` avec ses `Controls` Storybook (navigation d'étapes, bloc de lecture, barre d'actions, cadre de champ) avant de le faire varier dans un écran entier.
- Isoler les choix de mise en page (colonne latérale, encadrement des sections, barre fixe en bas, disposition en une ou deux colonnes) dans des props dédiées, afin de basculer une seule variable à la fois en revue.
- Construire les parcours complets au niveau `Écrans` par assemblage de ces compositions. Quand on ajoute un second workflow métier (par exemple un circuit d'autorisation), on l'active par option sur le parcours de base sans dupliquer tout le dossier du prototype.

## Préparer une revue ou une réconciliation

- Une option encore ouverte avec le produit ou le design devient un contrôle Storybook sur la story de la composition concernée.
- Les captures d'un deck de décision se tirent directement des stories de compositions, pour qu'une diapositive montre un seul choix à la fois.
- Avant de fusionner deux branches de prototype, consigner en quelques lignes les décisions actées et les contrôles ouverts dans le `NOTES.md` du prototype.
