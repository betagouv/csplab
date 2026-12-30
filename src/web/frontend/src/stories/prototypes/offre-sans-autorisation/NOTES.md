# Proto « Offres sans autorisation (MVP) »

D'après le doc PO « Création manuelle des offres » (17/11/2026). On prototype d'abord le parcours **sans autorisation**,
pour avoir un parcours carré avant le circuit d'autorisation. Le proto « ATS — fiches de poste et offres » (avec
validation) reste à côté, inchangé, dans `creation-offre/`.

Ce dossier repart d'une copie des écrans du proto ATS, épurée de tout ce qui touche à la validation.

## Parcours

- **Mes offres d'emploi** : tableau (brouillons, publiées, dépubliées) filtré par puces de statut. Colonnes : intitulé
  (service · lieu · référence), statut + « depuis N jours », prochaine étape (jamais vide), responsable, mise en
  ligne, dépublication (rouge à moins de 7 jours), candidatures (lien vers le recrutement), menu « … ».
- **Créer une offre** : formulaire vide ou duplication (MVP ; la fiche de poste est post-MVP). Le créateur devient
  Responsable. La duplication remet le nombre de postes à 1 et vide les dates et les champs d'autorisation.
- **Formulaire en 5 étapes** : Annonce, Informations internes, Formulaire de candidature, Processus (facultatif),
  Équipe (facultatif). Rien n'est exigé pour enregistrer un brouillon ; « Passer cette étape » sur les étapes
  facultatives.
- **Page de l'offre** : sections modifiables (y compris une fois publiée) à gauche, encart de l'état à droite.
- **Publier** (parcours séparé, choix d'Alice) : aperçu candidat à gauche ; à droite, ce qui manque, la date de fin
  (date limite de candidature, au moins un mois sauf urgence), l'emplacement « Multidiffusion » (bientôt), le bouton.
  Publication immédiate.
- **Publiée** → **Dépubliée** : à la date de fin (retrait automatique) ou par « Retirer l'offre ». Les candidatures
  restent à traiter. **Prolonger** une offre dépubliée la remet en ligne.
- **Droits** : « Créer » et « Publier » par agent (Paramètres). Sans « Publier », l'agent prépare l'offre mais ne peut
  ni publier, ni prolonger, ni retirer (story 9).

## Choix et écarts avec le doc

- Le doc place « Publication » en 6e étape du formulaire ; Alice a choisi un **parcours Publier séparé**.
- Après création, on modifie l'offre sur la **page à sections** (choix d'Alice), pas en rejouant les étapes.
- **Compétences** : celles du métier cochées, ajout libre possible (doc). Changer de métier remplace les compétences
  cochées : c'est la question 1 « à trancher » du doc.
- Informations internes sans autorisation : seulement les références internes (les 6 champs d'autorisation
  n'apparaissent que si l'organisme a un circuit).
- Dates saisies au format AAAA-MM-JJ : CspInput n'accepte pas `type="date"` (manque du design system, à voir avec Lucas).

## Alignement sur le tableau des champs (PO, 17/11/2026)

- Annonce réorganisée selon les catégories du tableau : métadonnées, Le poste, Cadre du recrutement, Profil
  recherché, Conditions de travail, Employeur, Localisation. Mentions « Champ obligatoire » selon la colonne Modalité.
- Ajouts : lien vers l'avis de vacance au JO, diplôme d'État requis, spécialisation, langues avec niveau
  (niveau obligatoire si une langue est ajoutée), « Pas de lieu fixe », géolocalisation (adresse, pré-remplie avec
  celle de l'organisme), lieu d'affectation. Télétravail et Management deviennent des listes oui / non.
- Devenus facultatifs : descriptif du profil recherché. Devenus obligatoires : versant, nombre de postes (max 10),
  nature de l'emploi, descriptif de l'employeur, adresse.
- Publication : date de fin seule (= date limite de candidature, ≥ aujourd'hui + 1 mois
  sauf urgence). Pas de programmation (retour Alice, 18/11/2026) : l'offre est mise en ligne le jour où on publie, seule la date de fin se choisit.
- Champs « DAR » (motif, agent remplacé, code poste, RIFSEEP, cycle) : masqués sans circuit d'autorisation.
- « Mettre l'offre en pause » : remplacée par « Retirer l'offre » dans le menu « … » de la liste (retour PO, point 6 :
  pas de distinction entre pause et dépublication ; on remet en ligne en prolongeant).

## Retours PO du 19/11/2026

Numérotation L/F reprise d'une version reformulée par IA. Le document original de la PO (reçu ensuite) a été relu :
deux écarts corrigés, décrits sous F2 et sous « pause » ci-dessus. Le reste est conforme.

Liste des offres
- L1 Onglets par phase : En préparation, En ligne (ouvert par défaut), Terminées, Toutes. Avec un circuit
  d'autorisation, les statuts de validation se rangeront dans « En préparation ».
- L2 Colonne Statut seulement dans « Toutes » ; plus de « depuis N jours », la date de mise en ligne suffit.
- L3 Filtres dans un tiroir : responsable, service, lieu, catégorie.
- L4 En ligne : tri par date de fin croissante. Terminées : les plus récentes d'abord.
- L5 « dans N jours » écrit sous la date de fin (plus seulement la couleur), icône d'alerte à moins de 7 jours.
- L6 « Suivre les candidatures » retiré de Prochaine étape (« — » quand il n'y a rien à faire).
- L7 Plusieurs responsables : « Camille Moreau +1 », liste complète au survol.
- L8 « Créer une offre » en bouton principal. L9 « Dupliquer » ouvre directement le formulaire pré-rempli.
- L10 « Retirer l'offre » remplace « Mettre en pause » (voir plus haut).
- L11 « Compléter l'annonce » affiche « 10 / 13 champs obligatoires ».
- L12 « Fin de publication » partout. L13 « Statut » partout. L14 Recherche : « Intitulé, lieu, référence ».
- L15 Sous-titre : « en préparation, en ligne et terminées ».

Formulaire
- F1 Une suite de huit écrans de gauche à droite, la même à la création et sur la page de l'offre : Le poste, Cadre
  du recrutement, Profil et conditions, Employeur et lieux, Informations internes, Candidature, Étapes de
  recrutement (facultatif), Équipe de recrutement (facultatif). Étapes cliquables, cochées quand complètes.
- F2 (point 4 du document original) Processus et Équipe restent dans la suite d'écrans, mais reprennent les écrans
  existants : `EtapesRecrutementOffre.vue` copie `EtapesRecrutementList` (textes, liste ordonnable, encadré) et
  `EquipeRecrutementOffre.vue` copie `EquipeRecrutementSection` (tableau Membre, Rôle, Poste, Courriel). À
  l'intégration : brancher les vrais composants. Journal d'activité : sorti du formulaire, ouvert depuis le menu
  « … » de l'offre, présenté comme l'historique d'une candidature (« N activités récentes »).
- F3 Messages d'information en bandeau au-dessus du titre (`PageAts`, prop `bandeaux`).
- F4 Récapitulatif « Avant de publier » : coché / à remplir par étape, « Plus que N champs obligatoires… ».
- F5 Astérisque rouge sur les champs obligatoires (au lieu de « Champ obligatoire »).
- F6 Les alertes « à corriger » n'apparaissent qu'après une tentative de publication (`tentatives` dans aide.ts).
- F7 Versant et organisme de rattachement retirés du formulaire (déduits de l'organisme).
- F8 Catégorie, Corps, puis Grade. Nature de l'emploi : un choix unique (fonctionnaires uniquement, fonctionnaires
  et contractuels, contractuels uniquement).
- F9 Plusieurs lieux (« Ajouter un lieu »), chacun avec une adresse à suggestions (simulées ; la Base adresse
  nationale en vrai) et sa géolocalisation. « Pas de lieu fixe » gardé en attendant la DGAFP.
- F10 Publication programmée retirée (18/11). F11 « Multidiffusion : bientôt » retiré. F12 Mention « pas de
  circuit d'autorisation » retirée.

Réponses aux questions
- Q1 Sous l'intitulé : service · lieu(x) · référence. Le service vient de la fiche de poste du jeu de données (ou
  de l'offre dupliquée) : il n'est saisi nulle part dans le formulaire. Le lieu vient de l'étape « Employeur et
  lieux ». La référence est la référence interne de l'ATS (OFF-…). À trancher : ajouter un champ « Service ».
- Q2 « Champs obligatoires seulement » : pas fait. Avec les étapes et le récapitulatif, on va directement aux
  champs manquants ; à tester avant d'ajouter ce filtre.

## Restructuration demandée par Alice (25/11/2026)

- **Étapes** : 7 étapes en deux parties. *Annonce visible du candidat* : Le poste, Le cadre du recrutement, Le métier (page dédiée au métier et aux compétences), Le profil recherché (ex-« Profil et conditions »), L'environnement de travail (ex-« Employeur et lieux ») — ordre et titres revus le 25/11. *Paramétrage des candidatures* : Formulaire (questions), Documents (pièces demandées).
- **Retirées** : Informations internes (France Travail, référence interne), Étapes de recrutement, Équipe de recrutement. Les composants `FormInterne`, `EtapesRecrutementOffre`, `EquipeRecrutementOffre` et `RecapPublication` restent dans le dossier, inutilisés.
- **Création** : plus d'écran de choix. « Créer une offre » ouvre le formulaire vide ; « Dupliquer » (menu « … ») ouvre le formulaire pré-rempli. Une page par étape, étapes groupées par partie à gauche. Enregistrement automatique, « Enregistrer et quitter » à tout moment ; « Publier » s'active quand tous les champs obligatoires sont remplis.
- **Publication** : page « Vérifier et publier » (aperçu candidat + date de fin) → « Valider la publication » → fenêtre de succès : « Afficher le recrutement » ou « Retourner aux offres ».
- **Page de l'offre** : structure inspirée de Malt. En-tête, « Accéder à : », bloc « À compléter avant de publier » (champs obligatoires manquants par étape, bouton « Compléter »), puis un bloc par étape avec un crayon. La modification se fait dans le bloc (Annuler / Enregistrer). Prolonger : fenêtre ; Retirer : menu « … ».
- **Choix pris par Claude, à valider** :
  - modification sur place dans le bloc (pas de panneau latéral) ;
  - blocs Formulaire et Documents verrouillés une fois l'offre publiée ;
  - « Publier » désactivé tant qu'il manque des champs obligatoires.
- **Écran du recrutement** : simplifié pour le proto (0 candidature juste après la publication). Dans l'outil, c'est l'écran existant du recrutement qui s'ouvre.
- **À tester** : place du métier et des compétences (étape dédiée ou dans « Le profil recherché »).

## Blocage technique (à signaler à Lucas)

- 19/11/2026 : les dépendances installées sur le poste sont celles d'une branche plus récente (proto/vision-csp).
  Storybook affiche des erreurs de types sans lien avec le proto (fenêtre « vue-tsc », à fermer). La réinstallation
  (`pnpm install --frozen-lockfile`) échoue : pnpm 12.9.1 plante au démarrage (« SyntaxError: Invalid or unexpected
  token » sur son propre exécutable). Le prototype s'affiche et fonctionne malgré tout.

## Manques design system (repris du proto ATS)

- CspTextarea, CspCheckboxGroup, CspRadioGroup : pas d'aide (« hint ») ni de message d'information ; contourné
  par `ChampSimple.vue`.
- CspInput : pas de type date.

## Tableau « Mes offres d'emploi » par statut (Alice, 25/11/2026)

- Onglets par statut : Brouillon, En ligne, En pause, Archivée, Toutes (remplacent En préparation / En ligne / Terminées).
  Pas d'onglet « À valider » : ce proto reste sans autorisation (choix d'Alice). À reprendre dans le proto avec autorisation.
- Colonnes, socle commun : Offre d'emploi (intitulé, service · lieu · référence), Statut, Responsable, Activité sur l'offre,
  Fin de publication (En ligne, En pause selon le cas, Toutes), Candidatures (sauf Brouillon), Actions.
  Retirées : « Prochaine étape » et « Mise en ligne ».
- Activité sur l'offre : « Modifiée le… », « Publiée le… », « Mise en pause le… », « Archivée le… ».
- Interprétation à valider : « En pause » = l'ancien statut « Dépubliée » (retirée, prolongeable). La fin de publication
  ne s'affiche pour une offre en pause que si la date n'est pas passée (une échéance existe encore).
- Les offres archivées sont maintenant visibles dans la liste. Deux offres fictives ajoutées : une en pause avant sa date de fin,
  une archivée.
- Statut « Brouillon » renommé « En préparation » partout (onglet, badges, page de l'offre, formulaire) — demande d'Alice.

## Offres en pause : « Remettre en ligne » (Alice, 25/11/2026)

- Une offre en pause n'est pas forcément à prolonger : des recruteurs la mettent en pause quand ils ont assez de candidatures
  à traiter, puis la remettent en ligne s'ils en veulent d'autres. Le CTA devient « Remettre en ligne » (page de l'offre,
  menu « … » de la liste, colonne d'action).
- La fenêtre de remise en ligne garde la date de fin si elle n'est pas passée (modifiable) ; sinon elle en demande une nouvelle.
- Proposition à valider : l'action « Retirer l'offre » s'appelle désormais « Mettre en pause », comme le statut obtenu.

## « Mes offres d'emploi » : actions à faire (Alice, 25/11/2026)

- Encart « À faire » entre l'en-tête et les onglets, par priorité : offres qui se terminent dans moins de 7 jours (orange),
  puis offres prêtes à publier (vert). Les offres en préparation à compléter n'y sont pas : pas d'urgence (Alice).
  Un clic applique un filtre existant et ouvre l'onglet concerné : « Statut : En préparation · Prête à publier » ou
  « Fin de publication : Dans moins de 7 jours » (nouveaux filtres du tiroir). Pas d'état coloré sur la carte choisie.
  La vue filtrée est annoncée au-dessus du tableau (« Vue filtrée : » + étiquettes supprimables + « Supprimer les filtres »).
  Les compteurs des onglets restent les totaux, même filtrés (Alice).
  Une carte sans offre disparaît, l'encart aussi. Pas de filet sous l'en-tête dans ce cas.
- Bouton d'action sur la ligne, avant le menu « … » : Continuer, Publier, Prolonger (ouvre directement la fenêtre).
- Sans autorisation, « publier une offre validée » devient « publier une offre prête » (tous les champs obligatoires remplis).
- Colonne Statut : badge dans « Toutes » ; texte simple dans « En préparation » (Brouillon / Prête à publier ; plus tard
  À valider, Validée…) ; absente des autres onglets.
- Besoin design system : slot entre l'en-tête de page et les onglets (fait ici dans PageAts, propre au proto).
- Une seule offre concernée par une carte « À faire » : titre de la carte (« Une offre arrive à échéance », « Une offre prête
  à publier »), titre de l'offre (lien vers sa page), puis bouton d'action. Ancienne version : échéance
  (« Se termine dans 4 jours » / « Prête à publier ») et porte le bouton d'action (Prolonger, Publier). Pas d'ouverture
  automatique de l'offre : le comportement de la carte resterait imprévisible. À partir de 2 offres, la carte filtre le tableau.
- Cartes « À faire » harmonisées (Alice) : titre (« Une offre arrive à échéance » / « 2 offres prêtes à publier »), titre de
  l'offre s'il n'y en a qu'une, puis bouton : l'action (Prolonger, Publier) pour une offre, « Voir les offres » (filtre) sinon.
- Puis retour à la flèche (Alice) : un utilisateur rouvre l'offre avant de publier ou prolonger. Toute la carte est cliquable ;
  une offre → sa page ; plusieurs → le tableau filtré. Plus de bouton dans les cartes.

## Retours PO sur la liste et le formulaire (26/11/2026)

1. Carte « À faire » orange : « Une offre sera dépubliée automatiquement dans 4 jours » (plusieurs : « N offres seront
   dépubliées automatiquement dans moins de 7 jours »). Interprétation à valider : la PO a cité « Une offre va être dépubliée
   automatiquement… ». Le statut obtenu reste « En pause ».
2. Onglet « En préparation » : colonne « Champs obligatoires remplis » (x / y + jauge, verte quand c'est complet).
3. Action d'un brouillon incomplet : « Compléter » (au lieu de « Continuer »).
4. Dates saisies au format JJ-MM-AAAA (date de vacance, fin de publication, prolongation) ; stockées en AAAA-MM-JJ.
5. Corps et grades : plusieurs choix dans une liste fixe ; les corps proposés suivent la catégorie, les grades suivent les
   corps choisis. Liste illustrative (5 corps), à remplacer par le référentiel officiel.
6. Étape « Le métier » : Famille puis Métier (RMFP+) ; le sous-texte « Le domaine et le sous-domaine en sont déduits » est retiré.
   Familles fictives (reprises des domaines de l'extrait RMFP+ du proto).
7. « Ajouter une compétence » : seulement depuis la liste des compétences du RMFP (extrait fictif). Les compétences déjà
   saisies dans les données de démo restent affichées.
8. Langues : choix dans une liste fixe (10 langues, proposition).
9. Formulaire de candidature : bloc « Questions oui / non » avec RQTH et Fonctionnaire. Posées par défaut ; un interrupteur
   par question permet de ne pas la poser (Alice). Rappelées dans le bloc Formulaire de la page de l'offre. Libellés proposés, à valider.
- Écran étroit (Alice) : dans le formulaire en étapes, les parties 1 et 2 s'affichent côte à côte au-dessus du formulaire
  (plus de liste collée en haut qui recouvrait les champs).
- Besoin design system : sélection multiple dans une liste (combobox + étiquettes), faite ici dans ChoixMultiple (propre au proto) ;
  champ date au format JJ-MM-AAAA (ChampDate, propre au proto).

## Carte « fin de publication » raccourcie (27/11/2026)

- Titre : « 1 offre arrive en fin de publication » / « N offres arrivent en fin de publication », avec un repère orange
  « J-4 » (plusieurs offres : l'échéance la plus proche). Remplace « … sera dépubliée automatiquement dans N jours ».
- À valider avec la PO : son retour 1 demandait de dire clairement que la dépublication est automatique.
- Lecteur d'écran : « J-4 » est lu « fin dans 4 jours ».

## Revue UI avec l'équipe (27/11/2026)

**Page de l'offre**
- Onglets à la place de « Accéder à » : Annonce, Paramètres du recrutement, Diffusion, Activité. Les trois premiers
  reprennent les parties de la création. Le bloc « À compléter » et l'alerte de fin restent au-dessus des onglets.
- Onglet Activité : historique de toutes les modifications, avec la date et la personne (« Automatique » pour le
  retrait à la date de fin). Enregistrer un bloc ajoute une ligne avec les champs changés (ex. « « Le poste » modifié :
  Intitulé de l'offre »). Remplace le tiroir « Journal d'activité ». Modifications passées : fictives.
- Onglet Diffusion d'une offre en ligne : état de la publication sur chaque site. Un site ajouté après la publication
  est publié tout de suite (proposition).
- À trancher : l'onglet s'appelle « Paramètres du recrutement », la partie 2 de la création « Paramétrage des candidatures ».

**Création**
- Partie 3 « Diffusion » (étape 8) : d'abord « Diffuser et gérer les candidatures dans l'ATS » ou « Diffuser
  uniquement », puis multidiffusion ou non, avec les sites à cocher (liste indicative, fictive).
  Propositions : « Diffuser uniquement » demande un lien ou une adresse électronique pour postuler (obligatoire),
  et la partie 2 affiche qu'elle ne s'applique pas. La gestion des candidatures ne change plus après publication ;
  les sites, si. Pas de recrutement créé pour une offre gérée hors ATS.
- Retiré de la liste des sites : « Place de l'emploi public » (ancien nom de Choisir le Service Public).
- Compétences RMFP+ : « Savoir-faire » ou « Connaissance » en texte secondaire à côté de chaque compétence, et dans la
  recherche. Classement fictif. Le RMFP+ compte environ 2 000 savoir-faire et plus de 1 000 connaissances (chiffres de l'équipe).
- Questions oui / non (RQTH, fonctionnaire) : « Non posée / Posée », présenté comme les documents, à la place du switch.
- Conditions de travail déplacées dans l'étape 5 « L'environnement de travail » (avec le temps de travail obligatoire).
- Lieux : un premier lieu est affiché d'emblée ; « Ajouter un autre lieu » sert à en mettre plusieurs.

**Liste des offres : offres téléversées (proposition à discuter)**
- Deux offres téléversées fictives, en ligne : étiquette « Téléversée » sous l'intitulé, « Hors ATS » dans la colonne
  Candidatures, pas de recrutement (absentes de « Mes recrutements »). Même affichage pour une offre « Diffuser uniquement ».
- Filtre « Candidatures » : gérées dans l'ATS, gérées hors ATS, offres téléversées.
- Question ouverte : d'où viennent les offres téléversées (import d'un fichier, flux) et qui les téléverse ?
- Tableau (27/11/2026) : colonne « Origine » (Créée manuellement / Téléversée, texte seul) dans tous les onglets sauf
  « En préparation », à la place de l'étiquette sous l'intitulé. Colonne « Candidatures » explicite : « N candidatures ·
  dans l'ATS » (lien) ou « Hors ATS · sur un autre site / par courriel ». Exemple fictif d'offre créée manuellement mais
  gérée hors ATS : OFF-2026-0127.

## Retours de Marion (PO) du 27/11/2026, arbitrés par Alice

Repris :
- **En ligne** : colonne « Origine » retirée. Candidatures : « 35 candidatures » (lien vers le recrutement), sans « dans
  l'ATS » ; « Hors ATS » sans lien pour une offre téléversée. Une offre hors ATS n'a que « Voir l'offre » et
  « Multidiffuser » dans son menu ; sa page est en lecture seule, sauf « Diffusion ».
- **En pause** : bouton « Remettre en ligne » dans la ligne (retiré du menu « … »).
- **Filtres** selon l'onglet : partout Date de publication, Fin de publication, Responsable, Lieu ; Statut dans « En
  préparation » et « Toutes » (là où la colonne existe). Retirés : Candidatures, Service, Catégorie.
- **Offre en préparation** : bloc « À compléter avant de publier » retiré ; à gauche, l'avancement par étape du
  formulaire (composant `NavEtapes`, partagé avec le formulaire de création) ; les onglets remontent.
- **Partie 2** renommée « Formulaire de candidature » (comme l'onglet) ; Documents en premier, questions ensuite.
- **Diffusion** : plus de choix « dans l'ATS / ailleurs » à la création, les candidatures sont toujours gérées dans
  l'ATS (une offre dupliquée aussi). Seules les offres téléversées sont hors ATS (OFF-2026-0127 devient téléversée).
- Lieu : « Lieu d'exercice des fonctions ».

Propositions de Claude, à valider :
- Étape 7 renommée « Questions » (« Formulaire » dans la partie « Formulaire de candidature » faisait doublon).
- Offre hors ATS : pas de « Prolonger » ni « Mettre en pause » (publication gérée ailleurs), ni dans « À faire ».
- Filtres de dates absents de « En préparation » : rien n'y est encore publié.
- Options des filtres de dates : « Depuis moins de 7 / 30 jours », « Depuis plus de 30 jours » ; « Dans moins de
  7 / 30 jours », « Date passée ».

Pas repris (choix d'Alice) : colonne « Mise en pause », partie 4 (processus et équipe), « Publier » puis écran de
multidiffusion à part, ajustements métier / famille.

## Partie 3 « Multidiffusion » (Alice, 27/11/2026)

La partie 3 s'appelle « Multidiffusion » (l'onglet de la page de l'offre aussi), son étape « Sites de diffusion ».
« L'offre est par défaut publiée sur Choisir le Service Public. » Plus de question oui / non : on coche directement les
sites en plus. Cartes côte à côte, toute la carte est cliquable (la case reste le contrôle clavier) ; même structure
d'une carte à l'autre (CSS `subgrid`) : pastille et case, nom, public visé (icône), modalité (étiquette grise).
**À remplacer** : les pastilles à initiales tiennent lieu de logos (pas de logos dans le proto) ; les modalités
(« Publication sous 24 h », « Catégorie A uniquement »…) sont fictives.

Page de l'offre, onglet « Multidiffusion » (Alice, 27/11/2026) : les mêmes cartes en lecture, avec l'état de chaque site
(En ligne / Arrêtée et date, « Publiée à la mise en ligne de l'offre », « Non diffusée » en pointillés), et Choisir le
Service Public en tête. L'ancien encart « Publication sur les sites » est fondu dedans. Le crayon rouvre les cartes à cocher.

Offre en préparation (Alice, 27/11/2026) : les étapes à gauche seulement dans l'onglet « Annonce », sans « Partie 1 »
(propre au formulaire) ; pas dans les autres onglets, dont les étapes sont facultatives.

## Colonne « Dernière activité » (Alice, 30/11/2026)

« Activité sur l'offre » devient « Dernière activité », comme dans les autres tableaux de l'app : depuis quand a eu lieu
le dernier événement de l'offre (historique d'activité ; pour un brouillon, aussi la dernière modification enregistrée),
en relatif (« Aujourd'hui », « Hier », « Il y a 3 jours »). Triable ; tri par défaut hors « En ligne ».

## Colonne « Statut » selon l'onglet (Alice, 30/11/2026)

- En préparation : Brouillon / Prête à publier (plus tard : À valider).
- En ligne : « Créée manuellement » ou « Téléversée », avec la date de création en dessous.
- En pause : « En pause », « depuis le [date] » en dessous.
Dates de création de démo recalculées : une offre téléversée est créée le jour de sa publication, une offre créée
à la main 5 jours avant (fictif).

## Onglet « Toutes » retiré, colonne « Actions » (Alice, 30/11/2026)

Plus d'onglet « Toutes » pour le MVP (et donc plus de badge de statut ni de filtre multi-statuts). Le bouton d'action
(Compléter, Publier, Prolonger, Remettre en ligne) et le menu « … » sont dans une même colonne « Actions », sur une ligne.

## Page de l'offre plus lisible (Alice, 30/11/2026)

- Onglet « Annonce », pour toute offre : sommaire des étapes à gauche (comme en création), qui suit la lecture ; un clic
  fait défiler jusqu'au bloc (et l'ouvre en modification s'il manque un champ obligatoire).
- Blocs : libellé petit et gris, valeur plus grande ; titres de bloc en gras ; les champs facultatifs vides sont
  regroupés en bas du bloc (« Non renseignés : … »). Les champs obligatoires manquants restent affichés (« À renseigner »).
- Onglet « Formulaire de candidature » en lecture (Alice, 30/11/2026) : les mêmes lignes qu'en modification (pièces,
  questions oui / non), avec la valeur en texte et une icône, sans format bouton : Obligatoire / Posée (pastille pleine,
  gras), Facultatif (pastille vide), Non demandé / Non posée (croix, gris). Questions libres en liste numérotée.

## Sélecteur de date (Alice, 30/11/2026)

Tous les champs date (`ChampDate` : date de vacance, fin de publication, prolongation, remise en ligne, date limite) ont
un bouton calendrier à côté du champ : un mois à la fois, semaine du lundi au dimanche, jour choisi en bleu, aujourd'hui
encadré, lien « Aujourd'hui ». On peut toujours taper JJ-MM-AAAA.
**Besoin design system** : le kit n'a pas de composant calendrier ; celui-ci est propre au proto (pas de dépendance
ajoutée). Reka UI propose un `Calendar` / `DatePicker` qui demande `@internationalized/date` en dépendance directe :
à voir avec Lucas pour un `CspDatePicker`.

## Écrans réels de l'app (30/11/2026) — blocage levé

Alice veut brancher le proto sur l'interface réellement développée (ex. tout le parcours de l'onglet Recrutements).
- Le 30/11/2026, `origin/main` a été fusionné dans `proto/creation-offre` (337 commits ; seul conflit : le registre
  d'icônes, régénéré). Storybook se construit. Les écrans actuels (`features/recrutements`, `candidatures`,
  `equipe-recrutement`, `etapes-recrutement` — `EtapesRecrutementList` est devenu `EtapesRecrutementSection`,
  `EquipeRecrutementSection` est devenu la vue `EquipeRecrutementView`) sont maintenant sur la branche.
- Sur `main`, les vues chargent leurs données par l'API (`@pinia/colada`) ; des données fictives existent pour les tests
  (`src/test/fixtures`, `src/test/handlers` avec `msw`). Pour les afficher dans Storybook, il faudra simuler l'API dans
  la story du proto (à faire côté proto, sans toucher la config).
- Sur ce poste, `pnpm icons` et la construction de Storybook modifient au passage `mise.lock` et `pnpm-lock.yaml`
  (version de `gh`, paquet `@pnpm/exe`) : changements écartés, sans rapport avec le proto. À signaler à Lucas.

## Vrais écrans « Recrutements » dans le proto (30/11/2026)

Demande d'Alice : remplacer la reproduction de « Mes recrutements » par les écrans réellement développés.
- Story 10 et lien « N candidatures » / « Voir le recrutement » d'une offre en ligne : ce sont maintenant les **vraies
  vues de l'application** (`RecrutementsView`, `RecrutementView`, kanban et liste des candidatures, panneau d'une
  candidature, activités, équipe, étapes), à côté du menu du proto. Dossier `vraie-app/`.
- Elles tournent dans une petite application à part (`VraiesPages.vue` : son routeur avec les vraies routes, Pinia,
  Pinia Colada), démarrée sur le parcours Recrutements. Toute sortie du parcours (ex. « Accueil » du fil d'Ariane)
  ramène à « Mes offres d'emploi » du proto.
- **Faux serveur** (`faux-serveur.ts`) : les appels `/recruteur/…` et `/utilisateur/…` sont servis par Mock Service
  Worker (`getResponse`), sans service worker ni réglage de Storybook. Recrutements tirés des offres du proto
  (`donnees.ts`), candidatures fictives générées au nombre affiché par le proto (`candidatures.ts`, changements
  d'étape gardés pendant la session). Le reste (équipe, étapes, étiquettes, messages, notes, documents) vient des
  données des tests de l'application (`src/test/fixtures`, `src/test/handlers`) : par exemple l'équipe montre
  « Jeanne Dupont », pas les responsables de l'offre.
- L'ancienne reproduction (`RecrutementsListe.vue`, `RecrutementOffre.vue`) reste dans le dossier, non branchée. Elle
  contenait des idées du proto absentes de l'app : prolonger ou retirer l'offre depuis le menu « … » d'un recrutement,
  alerte de fin de publication sous la date.
- À voir avec Lucas : ce montage (vraie app + faux serveur dans une story) pourrait devenir un outil commun du
  Storybook pour prototyper sur les écrans réels.

## Pont publication → préparation du recrutement (30/11/2026) — validé par Alice

Besoin (Alice) : une continuité claire entre la publication de l'offre et la préparation du recrutement (étapes,
responsable, équipe), fluide et incitative mais jamais obligatoire (comme Vinted / Leboncoin après une annonce).
Montée d'abord en story « 5 bis » à côté de la fenêtre de succès, puis **validée par Alice le même jour** : c'est
désormais le parcours normal (story 5), la fenêtre de succès est retirée (`pont.ts`, `PublicationReussie.vue`,
`vraie-app/BoutonPreparation.vue`).
- **Page « Votre offre est en ligne »** à la place de la fenêtre : confirmation, incitation à multidiffuser (reprise
  telle quelle), puis « Préparez votre recrutement » en trois cartes (étapes, responsable, équipe), chacune avec ce
  qui est déjà en place, une invitation et un lien vers le vrai écran. « Afficher le recrutement » ou « Plus tard,
  retourner aux offres ». Le ton est « vérifier », pas « créer » : le responsable est déjà la personne qui publie, les
  étapes viennent du modèle de l'organisme.
- **Bouton compact dans le vrai recrutement** : « Préparer le recrutement · 1/3 » sur la ligne du titre, à côté du
  menu « … ». Alice ne voulait pas d'encart au-dessus du kanban (en-têtes déjà trop hauts). Il ouvre un panneau latéral
  avec les trois points et « Ne plus afficher » ; il disparaît quand tout est fait.
- Hypothèses du proto : ouvrir l'écran des étapes ou de l'équipe compte comme « vérifié » ; le responsable compte
  comme fait d'office. Seules les offres publiées pendant la session ont le bouton (pas celles des données de départ).
- Intégration : le vrai `RecrutementView` n'a pas d'emplacement pour ce bouton ; le proto le glisse dans la zone
  d'actions de l'en-tête. Il faudra un emplacement prévu et un état « préparation » côté serveur.
- Le formulaire de l'offre n'a plus d'étapes « Étapes de recrutement » ni « Équipe de recrutement » (retirées
  avant cette variante) : ce pont est le seul endroit où la préparation du recrutement est proposée.

## Retours Alice du 30/11/2026 (suite)

- **Activité** : d'après la maquette Figma « Organisme - Historique d'activité » (pas encore développée sur `main`) :
  titre « Historique d'activité de l'offre » et aide, « N activités récentes » et bouton Filtres (types d'événement,
  auteur de l'action), lignes « Auteur a fait… » avec icône et date JJ/MM/AAAA (à HHhMM si l'heure est connue) ; une
  modification de plusieurs champs se déplie (« Déplier / Replier »). Composant `HistoriqueOffre.vue`. Historique de démo
  fictif (une modification de 3 champs ajoutée pour montrer le dépliage).
- **Multidiffusion en accordéon** (formulaire et page de l'offre) : case à cocher + nom du site ; on déplie pour le public
  visé et la modalité ; « Tous les sites » coche tout d'un coup. En lecture : état de chaque site en bout de ligne.
  Accordéon propre au proto (**besoin design system** : pas d'accordéon dans le kit). Offre en ligne : le bouton du bloc
  devient « Publier » ; « Offre publiée sur X » dans l'activité et en notification.
- **Incitation à multidiffuser** après la publication, si aucun site partenaire n'est choisi : encart dans la fenêtre de
  succès, bouton « Multidiffuser l'offre » vers l'onglet Multidiffusion, bloc ouvert.
- **Date limite de candidature** (= date de fin de publication) : dans l'aperçu candidat (drawer « Aperçu candidat »),
  sous le titre et rappelée dans « Pour candidater » ; « fixée à la publication » pour une offre en préparation.
  Pas dans l'onglet Annonce (Alice).
- **Statut « Prête à publier »** dès que les champs obligatoires sont remplis : sous le titre du formulaire
  (« En préparation · Brouillon / Prête à publier ») et en badge sur la page de l'offre. Avec le parcours de validation,
  il faudra aussi la validation.
- **Modalités des sites** : plus d'étiquette grise (« Publication immédiate » n'était pas clair pour la PO) ; une phrase
  qui dit ce qui se passe au clic sur « Publier » (« l'offre est immédiatement en ligne sur l'intranet »). Modalités fictives.
- **Site avec délai** (France Travail : 24 h, fictif) : le jour de la demande, l'état est « En cours de publication »
  (« Publication demandée le … · en ligne sous 24 heures »), pas « En ligne ». Idem dans la notification et dans la
  fenêtre de succès après publication.

## Retours PO du 01/12/2026

- **Onglet « En ligne »** : la colonne « Statut » (créée manuellement / téléversée) devient **« Date de publication »**
  (triable). L'idée « créée manuellement ou téléversée » disparaît des listes ; l'onglet « En pause » garde « En pause
  depuis… ».
- **Offre téléversée** : l'origine est indiquée dans l'en-tête de sa page (« Téléversée le … par … (fichier) ») ;
  « Candidatures gérées hors ATS » sur la ligne du statut, après la référence (Alice). Story 12.
- **Métier et famille dans l'ordre qu'on veut** : deux champs de recherche (`CspCombobox`), famille sur une ligne, avec sous le champ « Vous pouvez aussi commencer par le métier : sa famille se remplira automatiquement. » (masqué dès qu'une famille est choisie), puis métier sur la ligne suivante, les deux sur toute la largeur ; plus de texte gris sous les deux champs (Alice). Un métier
  choisi remplit sa famille ; une famille choisie resserre la liste des métiers sans rien taper, mais en tapant on cherche
  dans tous les métiers (en choisir un d'une autre famille change la famille). Recherche sans accents. Une vingtaine de
  métiers fictifs ajoutés pour éprouver la recherche (vrai référentiel RMFP+ à brancher).
  - Point technique : le champ Famille n'affiche pas tout seul une valeur changée par le métier ; le proto met son texte à
    jour à la main. À régler dans `CspCombobox` à l'intégration (synchroniser le texte affiché quand la valeur change de
    l'extérieur).
- **Compétences, deux affichages à comparer** : stories 3 bis (deux colonnes Savoir-faire / Connaissances, avec le
  nombre de cochées) et 3 ter (une liste, une étiquette de couleur par type, couleurs illustratives du DSFR bleu cumulus /
  violet glycine). Classement savoir-faire / connaissance toujours fictif.
- **Ajout d'une compétence à la main** (Alice, 01/12/2026, après deux essais : bouton à côté de la liste déroulante, puis
  lien « + Ajouter » sur chaque ligne, jugé trop petit et chargé) : bouton **« + Ajouter des compétences »** sous la
  liste, qui ouvre un panneau latéral (`CspDrawer` md) : recherche (sans accents), nombre de résultats, cases à cocher
  avec le type de chaque compétence, puis « Valider ». Les compétences déjà choisies y sont précochées (Alice) : on peut
  en ajouter et en retirer ; le haut du panneau indique « N compétences · N sélectionnées ».
- **Multidiffusion** : Intranet et Apec retirés pour cette version. Restent France Travail et LinkedIn. Logos de France
  Travail et LinkedIn à ajouter (Alice va les partager).
- **LinkedIn désactivé par l'organisme** (story 13) : la ligne reste, case grisée, « Désactivé par votre organisme » avec
  un cadenas. Case « Tous les sites » retirée (Alice, 01/12/2026). Réglé par la story, pas dans les données. À l'intégration : un réglage
  des sites par organisme (Paramètres).
- **Après publication : deux points au lieu de trois** : « Responsable et équipe de recrutement » réunis (même écran).
  Le bouton « Préparer le recrutement · N/2 » est maintenant aussi sur l'écran des étapes (au bout de la ligne du titre,
  aligné sur le titre, cet écran n'ayant pas de zone d'actions) ; panneau élargi en taille md (Alice) ; dans le panneau, le point de l'écran affiché porte « Vous êtes ici ».
- **Onglet « Recrutement » sur la page de l'offre** (piste à tester, story 14) : pour une offre avec un recrutement,
  explique le lien offre / recrutement, rappelle ce qui reste à préparer, puis trois cartes : Candidatures (dont
  nouvelles), Étapes (candidatures par étape), Équipe (responsables, membres), chacune avec un accès direct ; bouton
  « Ouvrir le recrutement ». Le lien « N candidatures » de l'en-tête ouvre cet onglet. Les étapes affichées sont celles du
  vrai kanban de démo (fixtures de l'application).
- **Logos** de France Travail et LinkedIn (fournis par Alice, `assets/`) à côté du nom de chaque site dans la
  multidiffusion, formulaire et page de l'offre (France Travail 24 px de haut, LinkedIn 14 px pour une même largeur, Alice) ; grisé quand le site est désactivé par l'organisme.
- **Offres téléversées, versées automatiquement par API** (Alice, 01/12/2026) : personne n'en est responsable (« — » dans
  la colonne Responsable) ni auteur ; l'activité dit « Offre versée par API depuis fichier (automatique) » puis « Offre
  publiée sur Choisir le Service Public (automatique) » ; l'en-tête dit « Téléversée automatiquement le … · Candidatures gérées hors ATS » (une seule ligne ; le nom du
  fichier est dans l'Activité seulement, Alice). Leur
  page n'a que les onglets Annonce et Activité (pas de formulaire de candidature ni de multidiffusion).
- **Données de démo** : la clé de stockage de session porte une version (`CLE` dans `store.ts`, passée à v13). À chaque
  modification des données de démo, l'augmenter : un onglet déjà ouvert repart alors des nouvelles données (Alice
  navigue toujours depuis « Mes offres », dans le même onglet).

## Paramètres de l'organisme : vrais écrans (01/12/2026)

- À la demande d'Alice, « Paramètres de l'organisme » (menu latéral, story 11) affiche les **vrais écrans** de
  l'application : Comptes utilisateurs, Étapes de recrutement, Étiquettes. Même montage que les Recrutements
  (`vraie-app/VraiesPages.vue`, `zone="parametres"`) ; le menu latéral suit l'écran affiché.
- Données : l'organisme (DREAL Occitanie) et ses membres viennent du proto (le superviseur, puis les agents ; postes et
  courriels fictifs) ; étapes et étiquettes viennent des données de test de l'application.
- L'ancien écran du proto (droits « Créer » et « Publier » des agents, `Parametres.vue`) n'est plus affiché ; le fichier
  est gardé. Ces droits n'existent pas dans la vraie application : à rediscuter s'ils doivent y entrer.
- **Type d'utilisateur en tableau comparatif** (Alice, 01/12/2026, inspiré des comparateurs de forfaits internet) : dans
  les tiroirs « Ajouter un utilisateur » et « Modifier les droits d'accès », les boutons radio sont remplacés par un
  tableau : trois colonnes à choisir d'un clic (Superviseur, Agent, **Agent rédacteur**) et les droits en lignes (✓ / —) :
  accès à l'espace, participation aux recrutements, créer et modifier des offres, publier des offres, inviter des
  utilisateurs, attribuer les responsables, paramétrer l'organisme. La colonne choisie est encadrée en bleu. Tiroir
  élargi en taille xl (42rem). `vraie-app/ComparatifTypes.vue`.
  - « Agent rédacteur » (nom provisoire, à valider) : troisième rôle ajouté par le proto aux listes de l'application
    (`vraie-app/roles.ts`, même exception d'import que `colonnes.ts`) ; il reprend le droit « Publier » de l'ancien écran
    du proto. Le rôle choisi est gardé pendant la session et s'affiche dans la colonne « Type d'utilisateur ».
  - À l'intégration : un vrai rôle (ou des droits) côté serveur ; un composant « tableau comparatif à choisir » pour le
    design system (rien d'équivalent aujourd'hui).

- **Ajout d'un utilisateur (02/12/2026)** : la recherche par courriel du proto trouve une personne dont le nom vient du courriel (prenom.nom@…), ou le membre déjà rattaché (« déjà rattaché à l'organisme » à l'ajout). La personne ajoutée apparaît dans la liste. Faux serveur du proto seulement : le gestionnaire des tests de l'application renvoie toujours la même personne.

- **Créer et publier séparés (retour PO, 02/12/2026)** : « Agent rédacteur » disparaît. Le tableau comparatif ne
  compare plus que superviseur et agent ; sous le tableau, deux cases « Offres d'emploi » (créer et modifier, publier),
  indépendantes, pour un agent. La colonne « Type d'utilisateur » affiche « Agent · crée / publie / crée et publie les
  offres ». Côté proto : un rôle de l'application par combinaison (`vraie-app/roles.ts`).
  - À l'intégration : des droits sur les offres portés par le serveur, à côté du rôle (pas de rôles combinés).
  - Itération (Alice, 02/12/2026) : les deux cases deviennent un choix facultatif à deux boutons radio, sous le titre
    « Droits de l'utilisateur sur les offres d'emploi » (mention « optionnel » en gris) et une phrase qui explique ce
    qu'est une offre : « Rédiger les offres » ou « Rédiger et publier les offres » (publier suppose de pouvoir
    modifier). Rien de choisi = aucun droit. Colonne : « Agent · rédige (et publie) les offres ».
    Point réglé ensuite par un troisième choix « Aucun droit sur les offres » (coché par défaut), pour pouvoir retirer
    les droits (Alice, 02/12/2026).
  - Itération (Alice, 02/12/2026) : ligne « Offres d'emploi » ajoutée en bas du tableau comparatif. Superviseur : ✓.
    Agent : « — » par défaut, puis « Rédaction uniquement » ou ✓ selon le choix du bloc. Le bloc « Droits de
    l'utilisateur sur les offres d'emploi » ne s'affiche que quand « Agent » est choisi.
    Mention « optionnel » retirée du titre : un choix est toujours coché (Alice, 02/12/2026).
- **Rôle dans le recrutement en tableau comparatif** (Alice, 02/12/2026), même structure que le type d'utilisateur :
  tiroirs « Ajouter un membre » et « Modifier les droits d'accès » de l'équipe d'un recrutement. Colonnes Responsable,
  Recruteur, Contributeur (seulement celles que l'application propose : sans le droit de nommer un responsable, pas de
  colonne Responsable) ; lignes tirées des descriptions des rôles de l'application : consulter les candidatures,
  rédiger des notes (tous) ; faire avancer les candidatures, communiquer avec les candidats, gérer le processus
  (responsable, recruteur) ; configurer les étapes, constituer l'équipe (responsable). Tiroir xl.
  `vraie-app/ComparatifRolesRecrutement.vue` (styles copiés de `ComparatifTypes.vue` : à factoriser en un composant
  « tableau comparatif à choisir » pour le design system).

## Vocabulaire : droits et rôle (Alice, 02/12/2026)

**Remplacé le 03/12/2026** : voir « Un compte, deux niveaux de rôle » en fin de fichier.

- **Droits** : les accès donnés au compte d'un utilisateur, une fois pour toutes, dans les paramètres de l'organisme
  (type superviseur ou agent, droits sur les offres). Ils répondent à « que peut faire cette personne chez nous ? ».
- **Rôle** : ce qu'on attend d'une personne dans un recrutement donné (responsable, recruteur, contributeur). Il se
  choisit à chaque recrutement. Il répond à « quelle est sa mission ici ? ».
- Dans le proto :
  - le tableau des rôles liste des missions, pas des droits ;
  - les rôles sont décrits ainsi : « Pilote le recrutement », « Fait avancer les candidatures », « Donne son avis sur
    les candidatures » ;
  - le champ s'appelle partout « Rôle dans le recrutement » ;
  - sous ce titre, dans le tableau, une phrase rend la distinction visible : « Le rôle définit la mission de la
    personne dans ce recrutement ; il peut être différent d'un recrutement à l'autre. » ;
  - sur l'équipe d'un recrutement, le menu et le tiroir « Modifier les droits d'accès » deviennent « Modifier le rôle ».
    Ce changement est fait par injection dans la page (`ComparatifRolesRecrutement.vue`).
- **Pour Lucas** : dans l'application, le libellé est dans `MembreActionsCell.vue` et dans le titre du tiroir de
  `EquipeRecrutementView.vue`, ainsi que dans le test associé. Les descriptions des rôles sont dans
  `equipe-recrutement.ts`. « Modifier les droits d'accès » reste juste dans les paramètres de l'organisme.

## Kanban d'un recrutement plus compact (Alice, 02/12/2026)

- Sur la maquette d'Alice, pour gagner de la place :
  - pas de statut visible par le candidat en pied de colonne ;
  - pas de liseré de couleur en tête des colonnes ;
  - dans la barre du dessus, le mode de vue (Kanban, Liste), la recherche et « Filtres » ont la même hauteur
    (2,25 rem, au lieu de 32, 35 et 39 px), alignés avec le nombre de candidatures.
  - complété le 03/12/2026 : cette barre reste sur une seule ligne en fenêtre étroite (la recherche rétrécit).
- Le reste est inchangé.
- Fait par une feuille de style du proto (`VraiesPages.vue`), sans toucher au code de l'application.
- **Pour Lucas** : dans l'application, cela correspond à :
  - `CandidatureKanbanColumn.vue` : pied `__hint` et `border-top` d'accent ;
  - `CandidaturesToolbar.vue` : hauteurs du `CspSegmentedControl` `sm`, de `CspSearchBar` et de `CspButton` `md`, qui
    ne sont pas harmonisées dans le design system.

## Un compte, deux niveaux de rôle (Alice et Marion, 03/12/2026)

- **Le compte** : créé (ou retrouvé) par le courriel dans « Ajouter un utilisateur ».
- **Rôle dans l'organisme** : superviseur, ou agent avec ou sans droits sur les offres (aucun, rédiger, rédiger et
  publier). « Droits » ne désigne plus que ce complément du rôle d'agent.
- **Rôle dans le recrutement** : responsable, recruteur, contributeur.
- Dans le proto :
  - « Type d'utilisateur » devient « Rôle dans l'organisme » (colonne et tiroirs des comptes utilisateurs) ;
  - la colonne « Rôle » de l'équipe d'un recrutement devient « Rôle dans le recrutement » ;
  - « Modifier les droits d'accès » devient « Modifier le rôle » aux deux niveaux (menu et tiroir) ;
  - l'introduction des comptes utilisateurs dit « selon le rôle qui leur est attribué ».
- Textes remplacés par `vraie-app/vocabulaire.ts`, colonnes par `vraie-app/roles.ts` (même exception d'import que
  `colonnes.ts`). Le code de l'application n'est pas modifié.
- **Pour Lucas** : `ROLE_FIELD_LABEL` (organisme.ts), colonne `role` d'`equipe-recrutement/columns.ts`,
  `AgentActionsCell.vue`, `MembreActionsCell.vue`, `OrganismeAgentsView.vue`, `EquipeRecrutementView.vue`.
- `FormEquipe.vue` et `EquipeRecrutementOffre.vue` ne sont plus affichés nulle part (fichiers gardés).

- Phrase sous « Rôle dans l'organisme » (Alice, 03/12/2026) : « Ce rôle s'applique à tout l'organisme. Le rôle dans
  chaque recrutement se choisit à part. »

## Paramètres du recrutement (Alice, 03/12/2026)

- Page d'un recrutement : le menu « … » est remplacé par un bouton tertiaire « Paramètres du recrutement »
  (`vraie-app/BoutonParametres.vue`).
- Il ouvre une page au format des « Paramètres de l'organisme » (`vraie-app/ParametresRecrutement.vue`), avec deux
  onglets qui reprennent les écrans existants : « Étapes de recrutement » et « Équipe de recrutement ».
- La page « Personnaliser les étapes de ce recrutement » est remplacée par l'onglet Étapes : les accès existants (onglet
  Recrutement de l'offre, bandeau de l'onglet) y mènent.
- L'onglet « Équipe de recrutement » de la page du recrutement est retiré (Alice, 03/12/2026), pour ne pas avoir
  l'équipe à deux endroits. Tous les accès à l'équipe mènent à l'onglet des paramètres.
- Routes ajoutées dans le routeur du proto seulement (`vraie-app/parametres-recrutement.ts`), application inchangée.
- **Pour Lucas** : routes (`router/routes.ts`), menu d'en-tête de `RecrutementView.vue`, `OffreEtapesRecrutementView.vue`.
  Les droits d'accès (`update_recrutement_etapes`, `list_recrutement_agents`) ne sont pas gérés onglet par onglet dans
  le proto. Le bouton ne s'affiche que si le menu « … » existait, donc avec le droit de modifier les étapes.

## Fin du parcours de création (Alice, 03/12/2026)

- **Page récapitulative avec vue candidat retirée** (`PublierOffre.vue`), ainsi que la page « Votre offre est en ligne »
  (`PublicationReussie.vue`) : fichiers supprimés, récupérables dans l'historique. « Aperçu candidat » reste dans l'en-tête.
- **Date de fin de publication en partie 3** (avec la case « Recrutement urgent »). Champ
  obligatoire avant la première publication, pré-rempli à un mois quand on ouvre l'étape ; contrôlé pendant la saisie.
  Offre en ligne : la date se change avec « Prolonger ».
- **« Publier » met l'offre en ligne au clic**, partout (formulaire, page de l'offre, liste « Mes offres »), puis ouvre la
  page de l'offre sur l'onglet Recrutement (`publication.ts`). Notification du design system (`CspToaster`) : « Votre offre
  a été créée et publiée » / « Le recrutement est ouvert, vous recevrez bientôt des candidatures. »
- **Bandeau « Paramétrez votre recrutement »** dans l'onglet Recrutement de l'offre, avec un bouton vers les Paramètres du
  recrutement. D'abord limité à la première visite, il est toujours affiché depuis le 03/12/2026 (Alice). La ligne « Reste à
  préparer » et le suivi qui allait avec (`pont.ts`) sont retirés : ils répétaient le bandeau.
- Perdus avec la page de succès, à replacer ou non : l'incitation à multidiffuser, et le délai de 24 heures de France
  Travail (toujours visible dans l'onglet Multidiffusion).
- **Confirmation depuis la liste « Mes offres »** (Alice, 03/12/2026) : « Publier l'offre ? », avec les sites et la date de
  fin, et un bouton « Voir l'offre » pour la relire avant (`ActionsOffreCell.vue`).
  Intitulé en évidence, une information par ligne, « Voir l'offre » dans le même bloc que l'offre (pas avec les boutons) : la phrase unique était peu lisible. Pas de confirmation dans le formulaire ni sur la page de l'offre.
- **Partie 3 renommée « Diffusion de l'offre »** (Alice, 03/12/2026 ; onglet « Diffusion » sur la page de l'offre), en deux
  étapes : 8 « Publication sur Choisir le Service Public » (`FormPublication.vue`, date de fin obligatoire, recrutement
  urgent) et 9 « Multidiffusion » (`FormDiffusion.vue`, facultatif). Remplace l'étape unique « Sites de diffusion ».
  La date porte l'étoile rouge des autres champs obligatoires, à la place du texte « Champ obligatoire ».
  Une fois l'offre en ligne, le bloc Publication n'a plus de crayon : la date se change avec « Prolonger ».
- **Bouton « Préparer le recrutement » et son panneau supprimés** (Alice, 03/12/2026 ; `BoutonPreparation.vue`). Remplace ce
  qui est dit plus haut dans « Pont publication → préparation ». Reste le bandeau de l'onglet Recrutement.
- Données de démo : date de fin ajoutée aux deux brouillons prêts à publier (version v14).

## Du recrutement vers l'offre (Alice, 03/12/2026)

- Page d'un recrutement : « Voir l'offre » au bout de la ligne d'informations sous le titre, au même format que les autres
  (icône et texte gris), souligné et cliquable (`vraie-app/LienOffre.vue`).
- Même chose sur la page de l'offre (Alice, 03/12/2026) : statut et référence sur une ligne, puis informations et
  « N candidatures » sur la suivante, au même format ; « N candidatures » ouvre l'onglet Recrutement. Composant commun : `shared/LienInfo.vue`.
- Page de l'offre : « En ligne jusqu'au… » raccourci en « Jusqu'au… » (le badge le dit déjà), pour tenir sur une ligne. En
  fenêtre étroite, les informations passent encore sur deux lignes.
- Sur les deux pages, la ligne d'informations prend toute la largeur, jusque sous les boutons d'action : l'en-tête est moins
  haut (`shared/entete.scss`).
- Essayés puis écartés par Alice : un lien bleu sur cette ligne (passait à la ligne), puis à droite des onglets.
- **Pour Lucas** : le recrutement doit connaître son offre ; `CspMeta` n'a pas de version cliquable ; dans `CspPageHeader`,
  les actions réservent leur largeur sur toute la hauteur de l'en-tête.

## Onglet « Hors ligne » (Alice, 03/12/2026)

- Dans « Mes offres d'emploi », l'onglet « En pause » devient **« Hors ligne »** : En préparation, En ligne, Hors ligne,
  Archivée. Il réunit deux statuts, en texte simple dans le tableau (pas de badge, Alice) : **« En pause »** (mise en pause à la main) et **« Publication terminée »**
  (date de fin atteinte). Une offre en pause dont la date de fin passe devient « Publication terminée ».
- Publication terminée : la colonne « Fin de publication » donne la date et « atteinte depuis x jours ».
- Sur la page de l'offre, le statut reste en badge, comme les autres statuts. L'action reste « Remettre en ligne » ; la fenêtre demande une nouvelle date si
  l'ancienne est passée.
- Mots écartés par Alice : « dépublié », « suspendu » (mal adapté à la fin de publication), « plus en ligne » (négation).
- À surveiller : « Hors ligne » et « Hors ATS » (colonne Candidatures) se ressemblent sans vouloir dire la même chose.

## « Historique d'activité » partout (Alice, 03/12/2026)

- Un seul nom pour la même chose, avec la même icône (`ri:history-line`) :
  - page d'une offre : onglet, titre et menu « … » (avant : « Activité », « Historique d'activité de l'offre ») ;
  - page d'un recrutement : onglet « Activités et tâches » et sa page à venir ;
  - panneau d'une candidature : l'encart « Dernières activités » ; son onglet s'appelait déjà « Historique d'activité ».
- Inchangés, car ce n'est pas l'historique : colonnes « Dernière activité » (une date) et « N activités récentes » (un nombre).
- À trancher : « Activités et tâches » annonçait aussi des tâches. Le nouveau nom ne les couvre pas.
- L'ancien prototype `creation-offre` n'est pas modifié (« Journal d'activité », « Historique »).
- **Pour Lucas** : `RECRUTEMENT_DETAIL_TAB_LABELS`, `ActivitesTachesView.vue`, `CandidatureActivites.vue`.

## Clôture d'un recrutement (Alice, 04/12/2026, ticket betagouv/csplab#2455)

Parcours « D » choisi par Alice : clôture guidée (B) et clôture suggérée (C). Stories 15 et 15 bis.
- **Action** : menu « … » à côté de « Paramètres du recrutement » (emplacement du ticket, choisi par défaut : Alice n'a
  pas tranché). « Clore le recrutement », ou « Rouvrir le recrutement » une fois clos.
- **Fenêtre guidée** : texte du ticket ; bilan (retenus, en cours, refusées) ; alerte du ticket selon le cas ; si l'offre
  est encore en ligne, case « Retirer aussi l'offre de Choisir le Service Public » (cochée, l'offre est archivée).
- **Règles du ticket** (`vraie-app/cloture.ts`) :
  - avec un candidat retenu, les candidatures en cours passent en refus ;
  - sans candidat retenu, elles restent à leur étape ;
  - ensuite, plus de changement d'étape : le proto retire le droit `change_etape_candidatures`, et l'application masque
    d'elle-même glisser-déposer, cases à cocher et « Changer d'étape » ;
  - le recrutement passe dans « Recrutements terminés ».
- **Recrutement terminé** : bandeau « Recrutement terminé le… Les candidatures ne peuvent plus changer d'étape », avec
  « Rouvrir le recrutement ». Rouvrir rend les changements d'étape ; les refus de la clôture restent. Une offre archivée
  par la clôture revient « Hors ligne » (en pause), on choisit ensuite de la remettre en ligne.
- **Bandeau au-dessus des onglets** (révisé par Alice, 04/12/2026) :
  - offre hors ligne : « Offre hors ligne · L'offre est arrivée en fin de publication. » ou « … · La publication de l'offre
    a été mise en pause. », sans bouton (« Clore le recrutement » reste dans le menu « … ») ;
  - sinon, un candidat à l'étape de recrutement : suggestion de clore, avec « Clore le recrutement ». Pas de « Plus tard » : le bandeau reste tant que la raison existe (Alice).
- **Données** : étape « Recrutement » (catégorie ACCEPTE) ajoutée au kanban de démonstration, et un candidat retenu dans
  « Gestionnaire de paie — renfort contractuels ».
- **Pas modélisé** : ce que voit le candidat (« Non retenue », « Ce recrutement est terminé »), la trace dans
  l'historique de chaque candidature, la candidature retirée par le candidat, le refus du serveur, le contrôle d'accès
  (responsables et superviseurs). L'événement « Recrutement clos » est dans l'historique d'activité de l'offre ; celui du
  recrutement est encore « à venir ».
- **Questions du ticket**, tranchées pour la démonstration (à valider en raffinement) : on peut rouvrir ; l'offre en ligne
  est retirée si on garde la case cochée.

## « Offre hors ligne » dans la liste des recrutements (Alice, 04/12/2026)

- « Recrutements en cours », colonne « Publication » : sous le nombre de jours, « Offre hors ligne » quand l'offre est en
  pause ou que sa publication est terminée (d'abord « Publication terminée », élargi par Alice pour couvrir les deux) (`vraie-app/PublicationRecrutementCell.vue`, posée par `colonnes.ts`).
- **Pour Lucas** : l'API des recrutements en cours ne donne pas l'état de publication de l'offre.

- Bouton de la page d'un recrutement renommé « Paramètres », avec l'icône des réglages devant (Alice, 04/12/2026). La page
  qu'il ouvre s'appelle toujours « Paramètres du recrutement ».

### Retours PO sur la clôture (04/12/2026)

1. Alerte sans candidat retenu : « … le candidat verra le statut « Offre close » : « Ce recrutement est terminé ». »
2. « Rouvrir le recrutement » seulement dans le menu « … » : retiré du bandeau du recrutement terminé.
3. et 4. La clôture archive toujours l'offre ; si elle est encore en ligne, elle est retirée de Choisir le Service Public.
   Plus de case pour la garder en ligne : la fenêtre l'annonce simplement. À la réouverture, l'offre revient « Hors ligne ».
5. Bilan : candidats retenus rapportés au nombre de postes ouverts (« 1 / 1 retenu pour 1 poste ouvert »).

- Bandeaux de la page d'un recrutement placés dans l'en-tête, sous la ligne d'informations, avec de l'espace avant le
  filet des onglets (Alice, 08/12/2026). Essayés avant : collés aux onglets (trop près), puis dans le contenu de l'onglet
  (moins lisible, et laissait croire que l'information ne concernait que les candidatures).

## Retours des tests utilisateurs, « à faire tout de suite » (09/12/2026)

Faits (numéros du tableau de restitution) :
1. Compteur de caractères sous les champs texte (`Compteur.vue`) et saisie bornée. Limites provisoires (`LIMITES`,
   store.ts) : intitulé 150, descriptif du poste 4 000, profil 2 000, employeur 1 000, service 2 000, conditions 1 000,
   rémunération 150, informations complémentaires 1 000. **À confirmer avec Choisir le Service Public.**
2. « Fondement juridique du contrat » : texte d'aide, explication de l'article choisi, lien Légifrance (recherche).
   **Explications et liens provisoires, à faire valider par un juriste.**
3. RQTH : « Non posée » par défaut, question « Souhaitez-vous déclarer une RQTH ? ».
4. « (F/H) » ajouté automatiquement (`titreAffiche`), visible sous l'intitulé et dans l'aperçu ; un « H/F » tapé est retiré.
5. Panneau « Ajouter des compétences » : filtre Toutes / Savoir-faire / Connaissances.
6. Nombre de postes facultatif, 1 par défaut ; « Ajouter un poste identique » ouvre le champ « Nombre de postes identiques ».
7. « Voir l'aperçu candidat » à la dernière étape, avant « Publier ».
8. Aide sous « Nature de l'emploi », selon le choix (fonctionnaires uniquement, les deux, contractuels uniquement).
   **Textes à valider (DGAFP).**
9. Catégorie A+.
10. Suivi des étapes : « N champs à corriger » en rouge pour un champ rempli mais invalide (date de fin trop proche,
    langue sans niveau), distinct de « à remplir » et de « Facultatif ». Bouton « Enregistrer et passer à la suite », avec
    une confirmation « « Étape » enregistré. ».
11. « Quotité du poste » (temps complet, temps non complet : moins de 35 h) ; « Temps incomplet » retiré ; aide : le temps
    partiel est demandé ensuite par l'agent. **Vocabulaire à valider par un expert RH.**
12. « Date non connue » pour un poste susceptible d'être vacant. La saisie avec « / » était déjà acceptée.
13. Raccourcis 1, 2 et 3 mois pour la date de fin ; « le dernier jour est inclus », « en ligne jusqu'au … inclus ».
14. « Mes offres » : référence sur sa ligne (« Réf. … ») et nombre de candidatures en gras.
15. Télétravail : Oui, Télétravail possible, Non.
16. Exemples pour « Conditions particulières » (astreintes…) et frontière avec « Informations complémentaires ».
17. Diplôme d'État : source indiquée (RNCP). **À confirmer.**
18. Documents : « Vous pourrez demander d'autres pièces aux candidats plus tard… ».
19. Aperçu : plus de « Non » (management dans les étiquettes seulement, télétravail « Non » masqué) ; « Pas de diplôme
    d'État requis » quand aucun n'est choisi.
20. « Pas de lieu fixe » : pas reproduit dans l'aperçu ; l'adresse du premier lieu n'est plus gardée et l'aperçu s'appuie
    sur la case cochée.
23. Aperçu : « Date de prise de poste : à partir du … » (ou « à définir »).

Pas faits, en attente d'une décision :
21. « Programmer la publication » : le prototype n'a pas de date de début (mise en ligne au clic sur « Publier »).

### Deuxième passe (Alice, 09/12/2026)

- « (F/H) » aussi dans le titre de la page (formulaire et page de l'offre).
- Toutes les questions oui / non « Non posée » par défaut.
- Nombre de postes : toujours le champ « Nombre de postes », 1 pré-rempli, chiffres seulement ; au-delà de 1, une
  explication s'affiche (postes identiques, une seule offre) ; revenir à 1 la retire. Le bouton « Ajouter un poste » est
  retiré.
- Télétravail : Télétravail possible, 100 % télétravail, Pas de télétravail (anciennes valeurs relues). Aperçu : « Pas de
  télétravail » n'est pas affiché.
- Diplôme d'État seul sur sa ligne ; fondement juridique sur toute la largeur du bloc.
- Nature de l'emploi : l'aide s'affiche sous la réponse choisie.
- Quotité du poste en boutons radio ; « Temps partiel » visible mais grisé, avec son explication en sous-texte.
- Rémunération : plus de compteur.
- Documents : « Pour chaque pièce… » retiré.
- « Mes offres » : colonne « Référence » ; la référence n'est plus sous l'intitulé.
- Recrutement urgent : 15 jours de publication au minimum, annoncés sous la case et contrôlés sur la date de fin.
  (Interprétation du retour « c'est 15 jours annoncé » : durée minimale de publication. À confirmer.)
- Ajouts cités par un seul groupe : « Doctorat (Bac + 8) » dans le niveau d'études (« Bac + 5 et plus » devient
  « Bac + 5 ») ; le lien de l'avis au Journal officiel doit mener à legifrance.gouv.fr, sinon un message d'erreur.
- Raccourcis 1, 2 et 3 mois déplacés dans le calendrier de la date de fin (Alice, 10/12/2026) : on choisit un raccourci
  ou une date. `ChampDate` accepte une liste `raccourcis` ; sans raccourcis, il garde le lien « Aujourd'hui ».
- « Enregistrer et continuer » remplace « Enregistrer et passer à la suite » (Alice, 10/12/2026). Si des champs
  obligatoires de l'étape sont vides, une fenêtre « Vous n'avez pas rempli tous les champs obligatoires » propose
  « Afficher les champs » (principal : champs en erreur « Ce champ est obligatoire. », défilement et curseur sur le
  premier) ou « Continuer quand même » (secondaire). Une étape contrôlée garde ses champs vides en erreur jusqu'à ce
  qu'ils soient remplis. `ChampSimple` et `ChampOffre` s'affichent en erreur d'après leur libellé (ou `cle` / `manquant`).
  Libellés du suivi alignés sur le formulaire : « Fondement juridique du contrat », « Quotité du poste ».
  **Besoin design system** : un état d'erreur commun aux champs (barre rouge à gauche, libellé et message rouges) pour
  les groupes de boutons radio et les listes, qui ne l'ont pas aujourd'hui.
- « Date de vacance » affichée et obligatoire seulement pour « Poste vacant » ou « Poste susceptible d'être vacant » :
  masquée tant qu'aucun statut n'est choisi et pour une création de poste (Alice, 10/12/2026). L'aperçu suit la même
  règle (`avecDateVacance`, store.ts).
- Aide et compteur de caractères sur la même ligne sous le champ : aide ou erreur à gauche, compteur à droite
  (`compteur` de `ChampOffre` et `ChampSimple`, Alice, 10/12/2026).

### Ordre des étapes « en entonnoir » (story 2 bis, Alice, 10/12/2026)

Retour des tests : classer l'annonce du plus général (l'organisme) au plus particulier (le candidat), et distinguer
l'organisme du service recruteur. Proposition, à comparer avec la story 2 (parties 2 et 3 inchangées) :
1. L'organisme : nom de l'organisme (repris des paramètres), « Présentation de l'organisme » (obligatoire).
2. Le service recruteur : « Nom du service » (nouveau champ), « Présentation du service », lieux.
3. Le poste. 4. Le métier. 5. Le cadre du recrutement.
6. Les conditions de travail : quotité, télétravail, conditions particulières, rémunération, informations complémentaires.
7. Le profil recherché.
L'ancienne étape « L'environnement de travail » est répartie entre 1, 2 et 6. Option `ordre` d'`AtsApp`, liste
`ETAPES_OFFRE` remplie selon l'ordre (`choisirOrdre`, etapes.ts). Piste ouverte : place du cadre du recrutement avant le poste.

**Marque employeur** (Alice, 10/12/2026) : la présentation de l'organisme est rédigée par le superviseur dans un nouvel
onglet « Marque employeur » des Paramètres de l'organisme (story 11 ; `vraie-app/MarqueEmployeur.vue`, onglet et route
ajoutés au routeur du proto par `vraie-app/marque-employeur.ts`). L'étape « L'organisme » de l'offre la reprend en
lecture seule (nom de l'organisme, texte, « Rédigée par … superviseur de l'organisme »). Elle n'est donc plus un champ
obligatoire pour l'agent. Nouvelle donnée `Organisme.presentation` ; version des données de démo passée à v15.
**Besoin produit** : la présentation existe-t-elle déjà côté Choisir le Service Public (page employeur) ?

**Ordre « en entonnoir », deuxième version** (Alice, 10/12/2026) : partie 1 en 5 étapes.
1. L'organisme (marque employeur, lecture seule).
2. Le cadre du recrutement : bloc « Service recruteur » (facultatif : nom et présentation, « inutile de le remplir si
   le service qui recrute est l'organisme lui-même »), bloc « Cadre du recrutement », bloc « Lieu du service recruteur »
   (une adresse seule : `LieuxPoste` en mode `simple`).
3. Le poste : les champs du poste, puis le bloc « Conditions de travail ».
4. Le métier. 5. Le profil recherché.
Les étapes « Le service recruteur » et « Les conditions de travail » de la première version sont retirées.
Puis (Alice, 10/12/2026) : le lieu du cadre du recrutement est l'adresse du service recruteur, facultative, gardée à
part (`Offre.adresseService`) ; le « Lieu d'exercice » du poste revient dans « Le poste », comme avant (plusieurs
lieux, lieu d'affectation, pas de lieu fixe), obligatoire.

**Articulation poste / métier** (Alice, 10/12/2026), en entonnoir : la partie 1 passe à 4 étapes (organisme, cadre,
poste, profil). « Le poste » enchaîne l'intitulé (avec « D'après le métier : utiliser « … » » une fois le métier
choisi), le métier et les compétences, puis le descriptif (aide : décrire ce qui est propre au poste, les compétences
s'affichent déjà dans l'annonce) et le management, le lieu d'exercice et les conditions de travail. Le nombre de postes
passe dans « Le cadre du recrutement », sous le statut. Technique : bloc du poste en `display: contents` et `order`.
Piste non faite : montrer les activités du métier comme source d'inspiration (le référentiel fictif n'en a pas).

**Retour sur l'articulation** (Alice, 10/12/2026) : on revient à 5 étapes, le métier avant le poste. Ordre de la partie 1 :
organisme, cadre du recrutement, métier, poste, profil. L'intitulé de l'offre devient la première question du cadre du
recrutement (suggestion « D'après le métier » si le métier est déjà choisi). L'adresse du service recruteur vient juste
sous sa présentation, dans le bloc « Service recruteur ». « Le poste » garde le descriptif (aide : ne pas répéter les
compétences), le management, le lieu d'exercice et les conditions de travail ; le nombre de postes reste dans le cadre.
Puis : le management passe dans « Conditions de travail », sous le télétravail (entonnoir seulement).
Puis : l'aide de l'intitulé ne mentionne plus « (F/H) ajouté automatiquement » (les deux pages).
Puis : le management seul sur sa ligne, sous la quotité et le télétravail, avant les conditions particulières.
Puis : lien vers la page employeur (`Organisme.pageEmployeur`), saisi par le superviseur dans l'onglet « Marque employeur » et affiché « Voir la page employeur » dans l'étape « L'organisme ». Adresse de démo fictive. Données de démo : CLE v16.

**Aperçu avant publication** (Alice, 10/12/2026, pages 2 et 2 bis) : les utilisateurs veulent l'aperçu avant de publier.
Dernière étape « Aperçu et publication » (étape 10 sur 10), dans la même page que les autres : la navigation à gauche
la montre après la partie 3, « Enregistrer et continuer » de la dernière étape y mène, et les boutons restent au même
endroit (« Précédent » à gauche ; « Enregistrer et quitter » et « Publier l'offre » à droite, là où était « Enregistrer
et continuer »). C'est ce qui manquait à l'ancienne page « Vérifier et publier » retirée le 03/12 (boutons ailleurs).
Le bouton de l'en-tête devient « Vérifier et publier » (« Vérifier l'offre » sans le droit Publier) : il mène à cette
étape, toujours actif ; « Publier l'offre » reste grisé tant qu'il manque des champs obligatoires. L'étape ne fait pas
partie des étapes de l'offre (page de l'offre, récapitulatif inchangés). « Publier » de la page de l'offre, de la liste
et de la carte « À faire » publie toujours directement.
Puis : « Publier » passe partout par cette étape (Alice, 10/12/2026) : page d'une offre en préparation, action de la ligne
dans « Mes offres » et colonne « Prochaine étape » affichent « Vérifier et publier » et ouvrent l'étape « Aperçu et
publication » (`ecranApercu` dans `suivi.ts`). La fenêtre de confirmation « Publier l'offre ? » de la liste (03/12) est
retirée : l'aperçu la remplace.

**Nombre de postes obligatoire** (Alice, 10/12/2026), dans les deux ordres ; 1 par défaut, donc en erreur seulement
s'il est vidé.

**Niveau des compétences** (Alice, 10/12/2026) : pour chaque compétence cochée, un niveau attendu facultatif de 1 à 3
(`NiveauCompetence.vue`, `Offre.niveauxCompetences`) ; un clic sur le niveau choisi le retire. Libellés à valider :
1 notions, 2 maîtrise, 3 expertise (dans l'aide du champ et au survol). Repris dans le récapitulatif et l'aperçu.
Puis : l'étape « Aperçu et publication » a la présentation d'une partie dans la navigation : « Partie 4 · Vérification
avant publication ».

**Éditeur de texte des champs longs** (Alice, 10/12/2026) : gras, italique, liste à puces, liste numérotée (barre
d'outils au-dessus du champ, raccourcis ⌘B / ⌘I, collage en texte seul). Champs : descriptif du poste, profil
recherché, présentation du service, conditions particulières, informations complémentaires, descriptif de
l'employeur, présentation de l'organisme (marque employeur). `EditeurTexte.vue` + `texteRiche.ts` : le texte reste
enregistré avec un balisage léger (« - » puce, « 1. » numéro, **gras**, *italique*), rendu dans l'aperçu candidat,
l'étape « L'organisme » et les blocs de la page de l'offre (`TexteRiche.vue`).
- **Pour Lucas / design system** : pas d'éditeur dans les `Csp*`. Le proto s'appuie sur les commandes d'édition du
  navigateur (`execCommand`, obsolète mais suffisant pour une démo). À l'intégration : un `CspRichTextEditor` (Tiptap,
  par exemple), et décider du format stocké (Markdown, HTML nettoyé) et de ce que reçoivent les sites de diffusion.
- Le compteur de caractères compte le balisage ; la limite n'est plus bloquante à la saisie (pas de `maxlength`).

## Passe du 10/12/2026 — 2 bis sans l'étape « L'organisme », quotité sans « Temps partiel »

- Retours équipe sur la 2 bis : l'étape « L'organisme » est retirée. La présentation de l'organisme et le lien vers
  la page employeur restent saisis dans « Marque employeur » et affichés dans l'annonce, sans étape dans le parcours.
  La partie 1 de la 2 bis compte 4 étapes : cadre, métier, poste, profil.
- Quotité du poste : l'option grisée « Temps partiel » est retirée. Restent « Temps complet » et « Temps non complet ».

## Passe du 10/12/2026 — nombre de postes en liste déroulante

- On reste sur le parcours 2 (Alice). Nombre de postes : liste déroulante de 1 à 10 (CspSelect), 1 par défaut,
  toujours obligatoire. Au-delà de 1, le même texte s'affiche sous le champ (postes identiques, une seule offre).
- Retour dev « champs pas assez uniformes, trop custom » : relu avec Alice. Trois cadres de champ coexistent
  (ChampSimple, ChampOffre, CspSelect seul), plusieurs formats d'aide, et des champs maison qui comblent des manques du
  kit (date avec calendrier, éditeur de texte, choix multiple en étiquettes, niveau 1-2-3, adresse avec suggestions,
  compteur). À trancher avec Lucas : un seul cadre de champ dans le kit, et lesquels de ces champs deviennent des Csp*.

## Passe du 10/12/2026 — harmonisation des champs (retour dev)

Règles appliquées au formulaire de l'annonce (parcours 2, et 2 bis par les mêmes champs) :

1. **Un seul cadre de champ.** ChampOffre reprend exactement le cadre de ChampSimple et des champs du kit : libellé
   14 px gras, aide grise sous le libellé, 8 px avant le champ, message sous le champ. Les champs qui n'avaient pas de
   cadre (Management, Nature du contrat, Niveaux, Spécialisation, Télétravail, Nom du service, Rémunération des
   contractuels, Lien JO, Corps, Grade) sont passés dans ChampSimple. L'ajustement de 4 px de FieldRow est retiré.
   ChampSimple reçoit `erreur` (message propre au champ, ex. lien JO mal formé).
2. **Deux formats d'aide.** Avant de remplir : texte gris sous le libellé. Pendant ou après : message sous le champ,
   même format partout (icône information bleue, 12 px) ; avertissement en orange, erreur en rouge. Le conseil 💡,
   « Publié sous la forme », la suggestion d'intitulé et l'explication du fondement juridique prennent ce format.
3. **Boutons radio jusqu'à 3 choix, liste au-delà.** Passent en radio : Management (Oui / Non, deux colonnes), Nature du
   contrat, Statut du poste, Niveau d'expérience, Télétravail. Restent en liste : Catégorie (4), Niveau d'études,
   Spécialisation, Diplôme, Fondement, Nombre de postes (10). Limite : un bouton radio facultatif ne peut pas être
   décoché une fois choisi (à trancher : option « Non renseigné » ou bouton « Effacer »).
4. **Largeur selon la réponse attendue.** Courte (nombre, catégorie, oui/non) : un tiers ; moyenne (nom du service,
   listes) : moitié ; longue (intitulé, lien, textes, fondement, diplôme) : toute la ligne. Catégorie passe au tiers,
   Nom du service à la moitié.

Pour Lucas : candidats au design system parmi les champs maison — ChampDate (calendrier), EditeurTexte, ChoixMultiple
(étiquettes), NiveauCompetence (1-2-3), LieuxPoste (adresse avec suggestions), Compteur ; et un cadre de champ unique
(libellé, aide, message, compteur) que les Csp* n'offrent pas entièrement.

### Ajustement (Alice, 10/12/2026)

- Règle révisée : un choix **facultatif** est toujours une liste déroulante, pour garder « Non renseigné » ; les boutons
  radio, **l'un sous l'autre** (règle du design system), sont réservés aux choix obligatoires de 3 options au plus
  (Nature de l'emploi, Statut du poste, Quotité). Management, Nature du contrat, Niveau d'expérience et Télétravail
  repassent en liste.
- Télétravail : Oui / Non seulement. « Oui » s'affiche « Télétravail possible » côté candidat ; « Non » n'est pas affiché.
  Les anciennes valeurs (« Pas de télétravail », « 100 % télétravail », « 2 jours… ») sont lues comme Non ou Oui.

## Passe du 10/12/2026 — parcours 2 : statut, management, descriptif du service

- Statut du poste (et date de vacance) déplacés du cadre du recrutement vers « Le poste », après le nombre de postes.
- Management sorti de « Le poste » : dans « L'environnement de travail », conditions de travail, seul sur sa ligne
  avant les conditions particulières (même place que dans la 2 bis).
- « Descriptif du service » retiré de l'environnement de travail ; il n'est plus affiché dans l'aperçu candidat
  (la 2 bis garde la « Présentation du service » dans le cadre).
- Niveau d'expérience et niveau d'études chacun sur sa ligne.
- La 2 bis n'est pas modifiée.

## Passe du 10/12/2026 — parcours 2 : environnement après le cadre

- Nouvel ordre de la partie 1 : Le poste, Le cadre du recrutement, L'environnement de travail, Le métier, Le profil
  recherché. Logique : ce que l'employeur propose (poste, cadre, conditions et rémunération, liée au cadre), puis ce
  qu'il attend du candidat (compétences, profil). Vigilance : le métier s'éloigne du descriptif du poste.
- Stories « 3 bis » et « 3 ter » (le métier) pointent maintenant sur l'étape 4. La 2 bis n'est pas modifiée.

## Passe du 10/12/2026 — parcours principal retenu

- Alice garde la story 2 (ordre actuel) et l'affichage 3 bis des compétences (deux colonnes) comme parcours principal.
  Les stories « 2 bis » (étapes en entonnoir) et « 3 ter » (compétences en étiquettes) sont retirées de Storybook.
- Le code de ces deux variantes (`ordre: 'entonnoir'`, `competences: 'tags'`) reste en place, inutilisé : à supprimer au
  moment de l'intégration, ou plus tôt si Alice le confirme.

## Passe du 10/12/2026 — test : suivi des étapes allégé (story « 2 ter »)

Proposition à tester, la story 2 n'est pas modifiée (option `navAllegee`, clé `NAV_ALLEGEE`) :
- plus de « Partie N » au-dessus des titres de partie ; la partie 4 devient une simple étape sous un trait ;
- une seule ligne par étape : numéro discret (sans pastille), titre, et l'état à droite — coche verte si l'étape est
  complète, pastille avec le nombre de champs obligatoires restants, alerte rouge s'il faut corriger ; « Facultatif »
  et « Relire l'offre avant de la publier » ne sont plus écrits. Le texte complet de l'état reste lu par les lecteurs
  d'écran.

Correctif : l'icône des messages sous le champ (« Publié sous la forme », suggestion d'intitulé, fondement juridique)
passait seule sur sa ligne depuis l'harmonisation ; elle reste maintenant sur la ligne du texte.
- Suite (Alice, 10/12/2026) : l'avancement de l'étape en toutes lettres (« Reste 2 champs obligatoires * sur 4 »,
  « Étape complétée », « 1 champ à corriger ») s'affiche à gauche du bouton « Enregistrer et continuer », seulement
  dans la story de test ; rien pour une étape facultative.

## Réorganisation du parcours 2 (Alice, 11/12/2026)

- Le métier (famille, métier, compétences) n'est plus une étape : il est dans « Le poste », entre l'intitulé et le descriptif du poste. La story 3 bis ouvre donc l'étape 1.
- « Le profil recherché » devient l'étape 2 : poste, profil, cadre, environnement de travail. La partie 1 compte 4 étapes, le parcours 9 au lieu de 10.
- Le nombre de postes et le statut du poste, avec la date de vacance, ouvrent « Le cadre du recrutement ».

## Tableau « Mes offres d'emploi » : nom du service retiré (Alice, 15/12/2026)

- Sous l'intitulé, seul le lieu reste : le nom du service n'est pas disponible pour l'instant. La recherche ne porte plus dessus non plus.

## Étape « Mode de candidature » (Alice, 16/12/2026)

- Nouvelle étape en tête de « Formulaire de candidature » : dans l'ATS (par défaut), par courriel (adresse obligatoire) ou sur une autre plateforme (lien obligatoire). Le format est contrôlé en quittant le champ. Remplace la règle du 27/11/2026 : « une offre créée dans l'ATS y gère toujours ses candidatures ».
- Hors ATS : « Documents » et « Questions » sont masquées, dans le formulaire et sur la page de l'offre (décision Alice). Le parcours passe de 10 à 8 étapes, aperçu compris. Les réglages déjà faits sont gardés si on revient à l'ATS.
- L'aperçu candidat donne l'adresse ou le lien ; pas d'onglet « Recrutement » après la publication.
- Une offre créée ici mais hors ATS se modifie, se prolonge, se met en pause et se duplique (avec son mode). Seule une offre téléversée reste en lecture seule.
- Une fois l'offre publiée, le mode ne change plus, mais l'adresse ou le lien reste modifiable (décision Alice) : une erreur ferait perdre des candidatures. Un champ vide ou mal écrit ne peut pas être enregistré. La correction est notée dans l'historique d'activité. Dans l'ATS, toute la partie reste verrouillée.

## Étape 4 « L'environnement de travail », ticket betagouv/csplab#2961 (Alice, 16/12/2026)

- Rémunération des fonctionnaires : affichée seulement si le poste est ouvert aux fonctionnaires, comme celle des contractuels. Dans l'annonce aussi. Tant que la nature de l'emploi n'est pas choisie (étape 3), aucun des deux champs n'apparaît.
- Liste des offres : le premier lieu, puis le nombre des autres (« Toulouse (31) +1 »).
- Poste itinérant : l'annonce est localisée dans le département de l'organisme, simulé (`departement`, « Haute-Garonne (31) »). Source à confirmer par Alice, probablement l'organisme.
- Télétravail et management : Oui, Non ou Non renseigné, affichés tels quels dans l'annonce. Remplace la règle du 10/12/2026 (« Non » masqué, étiquettes « Télétravail possible » et « Poste de management »). **Le critère 17 du ticket dit l'inverse** pour « Non renseigné » : à aligner.
- Lieu d'affectation : inchangé, texte libre facultatif.

## Filtres sur les candidatures, ticket betagouv/csplab#2824 (Alice, 17/12/2026)

- Panneau « Filtres » d'un recrutement : étapes, étiquettes, conversations non lues, date de candidature. Les filtres actifs s'affichent en tags gris sous la barre ; le bouton « Filtres » ne porte pas de nombre.
- Étiquettes en liste déroulante avec recherche dans le panneau, pour qu'il ne s'allonge pas.
- Code dans `filtres/`, partagé avec le prototype `filtres-candidatures`. Règles et composants utilisés : `../filtres-candidatures/NOTES.md`.
- Données : des étiquettes et plus de conversations non lues sur les candidatures.

## Rôle et étiquette d'un membre, ticket betagouv/csplab#1888 (Alice, 17/12/2026)

- Équipe d'un recrutement, menu « … » : l'entrée « Modifier l'étiquette » est retirée. « Modifier le rôle » ouvre un seul panneau, avec le rôle et l'étiquette, comme « Ajouter un membre ».
- Stories : « 14 quater » avec le panneau existant de l'application (boutons radio), pour le ticket ; « 14 bis » avec le tableau comparatif des rôles du proto, où il faut défiler pour voir l'étiquette.
- Libellés (Alice, 17/12/2026) : « Modifier le rôle » partout, comme décidé le 03/12/2026 ; plus de « droits d'accès ».
- Champ : « Étiquette membre recrutement », dans les panneaux « Ajouter un membre » et « Modifier le rôle ». C'est le nom du type d'étiquette dans l'application (`TAG_CATEGORY_TEXTS.recrutement_agent.option`). La colonne du tableau reste « Étiquette ».
- **Pour Lucas** : aucun nouveau composant. `AgentRoleForm` avec un emplacement `fields` comme `AgentAddForm`, et `TagSelect` dedans, avec un titre de champ réglable (« Étiquette » est écrit en dur) ; `MembreTagForm` et `tagChange` ne servent plus. À prévoir : une personne qui a le droit de changer l'étiquette mais pas le rôle (deux droits distincts dans l'application), et l'échec de l'un des deux enregistrements.

### 30/12/2026

- Mes offres d'emploi, recherche (ticket 2938, call du 30/12) : texte d'exemple « Nom d'une offre ou référence ». La recherche porte sur le nom et la référence ; le lieu se cherche seulement dans les filtres.
