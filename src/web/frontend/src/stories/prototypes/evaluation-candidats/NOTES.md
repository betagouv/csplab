# Proto « Évaluation des candidats »

Demande d'Alice (08/12/2026), remontée par des utilisateurs : certaines équipes évaluent les candidats dans un tableur
commun, pour avoir tous les retours au même endroit et les trier, puis faire valider le classement. Référence : la
« Grille de sélection et d'entretien » du ministère de la Culture (2025).

Ce dossier repart d'une **copie** du proto « Offres sans autorisation (MVP) » (`offre-sans-autorisation/`), qui reste
inchangé. Les données de démo sont séparées (clé de session `csplab-proto-evaluation-v1`).

## Ce que dit la grille du ministère de la Culture

- Deux temps : **grille de synthèse** (présélection sur dossier, une ligne par candidat), puis **fiche d'entretien**
  individuelle pré-remplie depuis la grille ; le résultat de l'entretien est reporté dans la grille.
- En-tête : service recruteur, entretien conduit par, autorité d'emploi, intitulé du poste, référence CSP, dates de
  publication.
- 5 critères notés 1 à 3 (3 compétences à compléter par poste, expérience, formation) ; total sur 15 coloré
  (5-8 orange, 9-11 jaune, 12-15 vert). Le classement = le tri sur le total.
- Autres outils d'aide à la décision (tests, références, CREP) : favorable / non favorable.
  Dans le proto : « Concluant / Non concluant », en texte simple, sans couleur (Alice, 08/12/2026 : « favorable » dans
  cette colonne se confondait avec l'avis du manager, colonne « Avis »).
- Priorités légales de mutation : un candidat prioritaire doit être reçu en entretien.
  Les priorités sont **cumulables** (Alice, 08/12/2026) : cases à cocher dans la fiche, « Oui (2) » dans la grille
  avec le détail au survol, « 2 priorités de mutation » dans le tiroir de validation. Démo : Léa Nicolas cumule
  rapprochement de conjoint et proche aidant.
- Une seule personne évalue (« entretien conduit par ») : pas de notes multiples par candidat.

## Écrans

- **Onglet « Évaluation »** dans le panneau d'une candidature (2e onglet), quel que soit l'affichage : profil
  statutaire, présélection (5 critères, total, autres outils, priorité de mutation, date d'entretien), entretien
  (motivation, rémunération attendue, comment le candidat a connu l'offre, observations, conclusion).
  **Sections titrées** (Alice, 08/12/2026 ; essayé en blocs encadrés, écarté : « moins ressembler à des blocs ») : Profil · Avis sur la candidature (5 critères, total, autres outils ; la date
  d'entretien n'est plus demandée : elle est remplie au passage à l'étape Entretien, Alice, 08/12/2026) · Priorité légale (champ de sélection multiple : le premier choix, puis « +1 », « +2 »… ; aide « Un
  candidat prioritaire doit être reçu en entretien ») . **Avis d'entretien** en dernière section (essayé en 1re position,
  puis remis à la fin par Alice) : bouton « Ajouter un avis d'entretien », puis un champ long,
  et la conclusion favorable / non favorable qui alimente la colonne « Avis » de la grille. Essayé en haut de la
  colonne de droite du panneau, puis **écarté** : tous les organismes n'utiliseront pas l'évaluation, les colonnes du
  kanban peuvent suffire à certains ; la colonne de droite doit rester commune à tous. Motivation, rémunération et
  « comment le candidat a connu l'offre » ne sont plus demandés.
- **Colonne de droite du panneau** (activités, étiquettes, note rapide), comme la maquette Figma : l'application la
  passe sous le contenu dès que le panneau fait moins de 64rem, donc sur la plupart des portables ; avec l'onglet
  Évaluation, la page défilait sans fin. Le proto utilise une copie du panneau (`evaluation/CandidaturePanelViewProto.vue`)
  qui la garde à droite jusqu'à 44rem, colonne de 18rem. À discuter à l'intégration.
  Panneau aussi **plus large** (Alice, 08/12/2026) : toute la largeur moins 12rem à partir d'un écran moyen, pour ne
  voir qu'un bout de la 1re colonne du kanban (l'application : 100vw − 36rem, entre 42 et 90rem).
- ~~A1. Affichage « Grille » à côté de Kanban et Liste~~ : écartée par Alice le 08/12/2026 au profit de A1 bis (« la
  version dans le menu fonctionne beaucoup mieux »). Retirée du proto.
- **A1 bis. Onglet « Grille de sélection »** (retenue, Alice, 08/12/2026) : la grille au niveau des onglets du
  recrutement (Candidatures · Grille de sélection · Historique d'activité). Le sélecteur de l'onglet Candidatures
  revient à Kanban / Liste ; la grille garde la recherche et les filtres. Raison : la grille n'est pas un autre affichage
  des mêmes candidatures mais une autre tâche (noter, classer, valider), avec son en-tête et son état. Nom choisi pour
  ne pas doubler « Évaluation » (onglet du panneau d'une candidature) et reprendre le vocabulaire de la grille.
  Contenu de la grille : en-tête remplie depuis l'offre, une ligne par candidat, notes modifiables dans le tableau,
  total, rang (ex aequo au même rang), tri par total par défaut.
  **Colonnes calées sur la fiche d'évaluation** (Alice, 08/12/2026) : rang, candidat, total, 5 critères, autres
  outils, priorité légale, avis d'entretien (conclusion). Retirées : suites de la présélection et de l'entretien
  (l'étape du kanban les donne déjà), statut, position actuelle et années d'expérience (dans le dossier du candidat).
  Raison : on ne doit pas se demander d'où sortent les champs, ni retrouver ce qui existe déjà ailleurs.
  Le Profil reste dans la fiche d'évaluation (décision d'Alice, 08/12/2026), mais pas dans la grille. « Valider le classement » enregistre qui et quand, et fige les notes jusqu'à « Rouvrir le classement ».
  Encart d'alerte pour les prioritaires sans entretien prévu.

- **Rappel du classement sur les cartes du kanban** (Alice, 08/12/2026) : sous la date, une pastille bleue avec le
  rang (« 1er », « 2e »…) et le total coloré sur 15 ; « À évaluer » ou « 3 / 5 notés » sinon. Au survol et pour les
  lecteurs d'écran : « 2e ex aequo sur 9 candidatures évaluées, 13 sur 15 ». Le rang est calculé sur tout le
  recrutement, le même dans la grille (il ne change plus avec la recherche ou les filtres). Le kanban est une copie de
  celui de l'application (`evaluation/kanban/`), seule la carte change.
  **Allégé** (Alice, 08/12/2026 : « trop de tags et de badges » avec les étiquettes des cartes) : trois façons à
  comparer (`shared/styleRappel.ts`), avec des étiquettes de démo sur les cartes.
  - « Discret » : texte gris sur la ligne de la date, « 🏅 2e · 13/15 », barré si refusé ;
  - « Pastilles » (1re version) : pastille bleue, total coloré, badge « Non favorable » ;
  - **« Coin » : retenue par Alice le 08/12/2026** (« classement discret en coin ») : le rang seul en haut à droite,
    le reste au survol, barré si refusé.
  Raison : les étiquettes sont le seul élément coloré de la carte ; le rappel ne doit pas leur faire concurrence.
  D'après la maquette Figma, les étiquettes tiennent sur 2 lignes puis « +N », et les cartes de la colonne Refusée sont
  grisées avec des étiquettes réduites à un point : l'avis non favorable n'a donc pas besoin d'un badge en plus.

- **Circuit de validation** (Alice, 08/12/2026) : l'équipe de recrutement (droits sur la grille) remplit la grille ;
  quand elle estime le classement juste, « Valider et envoyer pour vérification » (même tiroir : ordre, remontées,
  motifs). Les personnes identifiées comme valideuses voient la grille en **lecture seule** : « Valider le classement »
  (le recrutement est terminé) ou « Demander un changement d'ordre » (commentaire obligatoire). Le classement revient
  alors à l'équipe : encart avec la demande, notes de nouveau modifiables, le tiroir repart de l'ordre envoyé ; elle le
  renvoie (« Valider et renvoyer pour vérification »). Chaque passage garde qui et quand. Dans la grille : « Rang
  proposé » pendant la vérification, « Rang final » une fois validé ; sur les cartes du kanban, le rang final n'apparaît
  qu'une fois validé. « Rouvrir le classement » est retiré.
  Démo : un sélecteur « Voir la grille en tant que : Équipe de recrutement / Personne qui valide » (proto seulement),
  et les stories A2 (à vérifier), A2 bis (changement demandé), A2 ter (validé), A2 quater (kanban après validation).
  Hypothèses : la personne qui valide est un nouveau profil, en lecture sur la grille (Isabelle Fournier dans la démo) ;
  une seule personne valide pour l'instant (Alice, 09/12/2026).

- **Validation à deux rangs** (Alice, 08/12/2026) : « Valider le classement » ouvre un tiroir qui part de l'ordre des
  notes (candidatures évaluées seulement ; ex aequo dans l'ordre de la liste). On réordonne par glisser-déposer ; un
  candidat remonté au-dessus de sa place selon les notes demande un motif (priorité légale de mutation, résultat de
  l'entretien, autre) avant de pouvoir valider. Un encart rappelle les prioritaires pas encore remontés.
  Après validation : colonnes « Rang final » (flèche et motif au survol si remonté) et « Rang notes » dans la grille,
  tri par rang final ; sur les cartes du kanban, la pastille montre le rang final (flèche si remonté, coche sinon),
  le rang des notes reste dans l'infobulle. Raison : ne pas confondre l'ordre des notes (avis du manager) et la
  décision finale qui tient compte des priorités légales.
  Démo : Léa Nicolas (rapprochement de conjoint) remontée de la 4e à la 2e place.

## Hypothèses (à valider)

- Les 3 compétences notées reprennent les 3 premières compétences de l'offre.
- L'autorité d'emploi = l'organisme ; le service recruteur = le service de l'offre.
- Le profil statutaire (statut, catégorie, corps, position, années d'expérience) est affiché en lecture : on suppose
  qu'il vient du dossier du candidat.
- Une seule évaluation par candidature, modifiable par toute l'équipe (« Dernière modification par … »).
- La colonne **Genre** de la grille n'est pas reprise : le sexe figure dans les critères de discrimination prohibés
  rappelés par la grille elle-même. À discuter avec l'équipe (statistiques d'égalité ?).
- Valider le classement fige les notes (choix du proto, à confirmer). Rouvrir le classement efface l'ordre final.
- **Candidatures refusées** (décision d'Alice, 08/12/2026) : elles passent en avis « non favorable » mais **gardent
  leur rang**. Raison : le manager peut proposer un ordre qui sera revu au regard des priorités légales ; garder l'ordre
  initial reste utile. Affichage : rang barré en gris en haut à droite de la carte (la carte grisée du Figma porte
  l'avis), colonne « Avis » dans la grille. Passer une candidature à l'étape Refus (kanban ou panneau) met son avis à « non favorable ». À challenger
  avec l'équipe.

## Branchement dans les vrais écrans (proto seulement)

`evaluation/installer.ts` copie les routes de l'application avant de créer le routeur du proto : l'onglet « Grille de
sélection » reprend une copie de l'onglet Candidatures (`CandidaturesTabProto.vue`, barre sans sélecteur
`CandidaturesToolbarProto.vue`) avec la grille, copiée de la route Liste, et l'onglet « Évaluation » est ajouté à chaque
panneau. Les libellés et noms de routes partagés sont complétés le temps du proto puis remis. À l'intégration : de vrais
onglets plutôt que ces ajouts.

La page du recrutement est une copie (`RecrutementViewProto.vue`) : l'application lit l'onglet actif de la
page et celui du panneau d'une candidature dans la même clé de route (`meta.tab`). Quand le panneau est ouvert depuis la
grille, son onglet écrasait celui de la page (« Candidatures » s'affichait actif). À l'intégration : deux clés
distinctes, ou un onglet de page lu sur la route parente.

## Design system — manques identifiés

- **CspDataTable** : pas d'en-têtes groupés (la grille regroupe « Critères d'appréciation », « Suites données… ») ;
  pas de colonne figée à gauche (rang, candidat) pour un tableau large qui défile.
- **Notation compacte** : `CspSegmentedControl` n'accepte pas l'absence de valeur ; le proto utilise `NoteCritere.vue`
  (3 boutons radio, recliquer efface). Candidat à un composant partagé si la notation est retenue.
- **Total coloré** (`TotalNote.vue`) : paliers de couleur propres à la grille, faits avec les couleurs DSFR
  émeraude / tournesol / terre battue.
- **Sélection multiple** : pas de composant ; le proto assemble CspPopover et CspCheckboxGroup avec l'apparence de
  CspSelect (`shared/SelecteurMultiple.vue`), le champ montre le premier choix puis « +X ».
- **Accordéon** : pas de composant dans le design system. Le proto en monte un d'après l'accordéon du DSFR
  (`shared/SectionFiche.vue` : en-tête bouton bleu, chevron, fond bleu clair ouvert, traits fins ; le Profil reste affiché
  hors de l'accordéon (Alice), les autres sections sont fermées au départ ; fermées, elles
  reprennent l'essentiel sur leur ligne : total « 12 / 15 », « 2 priorités », conclusion « Favorable » ou « Non
  renseigné »), pour la story « 1 bis. Fiche d'évaluation en accordéon ». À noter : le DSFR déconseille
  l'accordéon dans une modale et avec des composants complexes (ici des notes et des champs de saisie).
- Saisie de date : toujours au format AAAA-MM-JJ (CspInput n'accepte pas `type="date"`, voir l'autre proto).

## Suite prévue

- A2 : classer dans le kanban (total sur les cartes, tri d'une colonne par total, repère priorité de mutation).
- B : espace d'échange de l'équipe à l'échelle du recrutement (B1 onglet « Échanges », B2 panneau latéral).

## Grille : avis en un clic et rang ajustable (09/12/2026)

- **Avis d'entretien en un clic** dans la grille, comme les notes : pouces favorable / défavorable (recliquer efface). Même donnée que la conclusion de la fiche. Figé en lecture seule (personne qui valide, classement envoyé).
- **Rang ajustable à la main** : nouvelle colonne « Rang proposé » (flèches monter / descendre), à côté du « Rang notes » calculé. Flèche bleue quand un candidat passe au-dessus de son rang des notes : le motif est demandé à l'envoi. Le tiroir d'envoi part de ce rang proposé. Après un changement d'ordre demandé, le rang proposé repart de l'ordre déjà envoyé.
- Manque design system : pas de cellule « réordonner » dans CspDataTable (flèches ou glisser-déposer de lignes) ; pas de contrôle segmenté à icônes sans valeur obligatoire (AvisRapide, NoteCritere).
- **Tiroir d'envoi simplifié** (Alice, 09/12/2026) : plus de liste à réordonner (doublon avec les flèches de la grille). Il ne demande que le motif des candidats placés au-dessus de leur rang des notes, puis envoie ; sinon « Le classement suit l'ordre des notes ».

## Avis général argumenté (09/12/2026)

- Colonne de la grille renommée **« Avis général »**. Dans la fiche, la conclusion de l'entretien devient « Avis général » avec les mêmes pouces (libellés Favorable / Défavorable). « Non favorable » devient « Défavorable » partout.
- **Un avis défavorable doit être argumenté** : le pouce ouvre une fenêtre avec un champ libre obligatoire ; l'avis n'est posé qu'à l'enregistrement. Dans la fiche, l'argumentaire s'affiche sous les pouces (« Modifier l'argumentaire ») ; dans la grille, il apparaît au survol du pouce.
- Mention, dans la fenêtre et sous les pouces de la fiche : « Les avis ne sont pas visibles des candidats, mais ils peuvent légalement demander à les consulter. » Formulation à faire valider (cadre de communication des documents administratifs).
- Décidé (Alice, 09/12/2026) : un passage à l'étape Refus pose l'avis défavorable sans demander d'argumentaire ; la fiche propose alors « Argumenter l'avis défavorable », sans obligation.

## Fiche d'évaluation : sections retenues (09/12/2026)

- Présentation **en sections titrées** retenue ; l'accordéon (1 bis) n'est pas retenu.
- Titres de sections en bleu (`--text-title-blue-france`) pour les repérer plus facilement.
- Ordre : Profil (inchangé, en tête), **Avis général** (pouces, argumentaire, mention sur la consultation, avis d'entretien en texte libre), **Avis détaillé** (5 critères, total, autres outils), **Priorité légale**.
- Circuit : une seule personne valide le classement pour l'instant.
- Texte libre de l'avis d'entretien retiré de la fiche (Alice, 09/12/2026) : les équipes utiliseront les notes du panneau.

## Kanban : essai du pouce de l'avis général (09/12/2026)

- Story 0 quater : en haut à droite de la carte, le pouce de l'avis général (vert plein favorable, rouge plein défavorable), puis le rang. Infobulle : avis, rang, total. Sans avis, la carte reste comme la version retenue (rang seul).
- Pas d'infobulle sur les cartes du kanban (Alice, 09/12/2026) : le survol n'est pas accessible et la carte s'attrape pour être déplacée. Ce qui est visible sur la carte doit se suffire ; le détail (total, argumentaire) est dans la fiche et la grille. Les lecteurs d'écran gardent la description complète.
- Grille : colonne « Avis général » juste après le nom du candidat (Alice, 09/12/2026).
