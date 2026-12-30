> Itérations de septembre retirées le 21 décembre 2026 : voir l'étiquette `archive/proto-espace-candidat-2026-12-21`. Les sections datées plus bas peuvent citer des fichiers qui n'existent plus.

# Notes — Prototype espace candidat

Statut : En exploration
Périmètre actif : suivi, page d'une candidature et conversations, ordinateur et téléphone (`Prototypes/Espace candidat/Ordinateur` et `…/Téléphone`, composant `EspaceSuivi.vue`).
Passe en cours : Aucune
Décisions actées : connexion FranceConnect obligatoire pour postuler ; modale gardée plutôt que pleine page et « Étape X sur N » du DSFR gardé tel quel (Alice, 30/12/2026, malgré les retours de Marion) ; date seule sur les cartes, sans « Dernière activité » ; l'encart « N conversations non lues » trie la liste (pas de vue filtrée, faute de filtres) ; onglet Documents en lecture seule, les pièces se gèrent dans la messagerie ; questions en choix segmenté Oui / Non comme dans la création d'offre ; candidature depuis l'offre en modale (pleine page sur téléphone), étapes Coordonnées, Documents, Questions, Récapitulatif avec l'indicateur d'étapes DSFR standard ; bouton « Postuler » à trois états selon l'offre (plateforme, site tiers, mail) ; suivi avec la candidature en panneau uniquement, cartes à deux zones de clic ; « Indicateur d'étapes » du DSFR au-dessus des onglets (Alice, 30/12/2026, avant : dans l'onglet Offre), fin contour, « État de la candidature » en surtitre, sans étape suivante ; l'accueil de l'espace candidat est le suivi des opportunités (bouton maison, pas de fil d'Ariane sur la liste, fil « Suivi des opportunités › intitulé » ailleurs) ; en onglets, les pièces de la candidature restent en lecture seule, le candidat ouvre lui-même une conversation seulement à partir de l'entretien, il peut toujours répondre ; les maquettes Figma font foi quand elles contredisent la spec PDF (liste, noms d'état, menu du bas) ; pas de panneau « Filtres », seulement le tri et l'encart ; date de dernière activité sur les cartes ; reprendre les designs des maquettes Figma ; concentrer l'effort sur les candidatures en cours et les messages ; partir de ce prototype ; une seule liste pour offres sauvegardées et candidatures (option A) ; états en onglets ; encart « Vous avez N conversations non lues » qui filtre la vue.
Options ouvertes : reprise des parcours téléphone en mobile first (prochaine étape, Alice 30/12/2026) ; à trancher : suivi en page d'accueil du site, une question par écran et filtres sur téléphone ; sujets plus larges : offres expirées, page de résultats de recherche, alertes, désistement, accueil téléphone, sections repliables, photo de document.

Sujet : expérience candidat (découverte d'offre → candidature → suivi), pensée à part de l'ATS
recruteur — pas une simple vue "candidat" du même outil.



## 30/12/2026 — Suivi téléphone : encart, bouton Filtrer, badge d'état

Retours d'Alice sur la version allégée :

- L'encart « Vous avez N conversations non lues » revient (il sert de redirection vers les non lues).
- Plus de puces ni de « Trier » : un bouton « Filtrer » (`CspDropdownMenu`). Par défaut aucun filtre et tri par date ; le menu propose Sauvegardées, Envoyées, etc. Premier choix « Toutes (7) ». Filtre actif : seul le bouton le dit (« Filtrer (1) ») ; la ligne garde « N opportunités » sans répéter le filtre (Alice : ça prend trop de place). Dernier choix du menu : « Conversations non lues (N) », qui ne garde que les opportunités avec un message non lu. Sur téléphone, l'encart « Vous avez N conversations non lues » applique ce filtre (sur ordinateur, il trie toujours par non lues).
- Détail de candidature : l'indicateur d'étapes n'a pas de format mobile dans le DSFR ; sur téléphone il est retiré et le badge d'état revient sous le titre. Sous le badge, seulement « Candidature déposée le … » ; l'employeur passe dans l'onglet Offre, avec le lieu et la date limite. Sur téléphone, ces informations sont une par ligne. Ordinateur inchangé.
## 30/12/2026 — Suivi, candidature et offre allégés sur téléphone

Demande d'Alice : les pages de suivi et d'offre « font très chargées et pas très mobile first ». Sur ordinateur, rien ne change.

- Suivi : titre sans introduction ; « N conversations non lues » sur une ligne fine (trie par non lues) ; puces filtrantes (`CspTagGroup` + `CspTag selectable`) à la place des onglets ; « 7 opportunités » et « Trier » (`CspDropdownMenu`) sur une ligne.
- Cartes : intitulé d'abord, employeur dessous, état et date sur une ligne, plus de flèche, conversations non lues dans la carte sans bande séparée.
- Détail de candidature : « Retour », titre, « employeur · déposée le … » sur une ligne, sans le badge d'état (déjà dans l'indicateur). Onglet Offre : lieu et date limite, présentation, rubriques en accordéons fermés, lien vers l'offre publiée à la fin.
- Page offre : pleine largeur sur fond blanc, employeur et direction sur une ligne, date limite dans les informations clés, description ouverte puis rubriques en accordéons ; Postuler reste collé en bas.
- Nouveau composant du prototype : `shared/suivi/SectionRepliable.vue` (accordéon fermé sur téléphone, section ouverte sur ordinateur). Manque design system : pas de `CspAccordion`, à prévoir.

## Burger, « Nos offres » et déconnexion (30 décembre 2026)

- Burger : les sous-menus sont toujours ouverts sous un intitulé de groupe en gras, sans flèche
  qui se déplie (Alice trouvait le sens des flèches ambigu) ; seuls les liens gardent une flèche
  à droite. `ListeLiens` prop `sousMenusOuverts`. Autre piste possible : un sous-menu qui glisse
  avec « ← Retour ».
- « Aide et informations » passe du profil au burger, avec À propos, Aide, Mentions légales.
- Onglet Profil : « Se déconnecter » seul, sous un trait (bouton tertiaire avec picto).
- Nouvelle page `variants/suivi/PageNosOffres.vue`, sur le modèle de « Nos offres » du site :
  recherche (mot-clé, localisation, Rechercher, Plus de filtres), « 51 236 offres trouvées »,
  « Sauvegarder la recherche », cartes de résultats (domaine, intitulé, employeur, lieu, date).
  Ouverte par l'onglet Offres, le menu Offres sur ordinateur, « Rechercher » de l'accueil et le
  fil d'Ariane de l'offre. Seule la première offre s'ouvre.

## Navigation des espaces connectés, version d'Alice (30 décembre 2026)

- Ordinateur : bouton d'en-tête « Espace candidat » (au lieu de « Mon espace candidat ») avec
  Suivi des opportunités, Recherches sauvegardées (les alertes) et Se déconnecter ; menu
  principal inchangé (Offres, Découvrir le service public, Employeurs, Territoires, Actualités).
- Téléphone : menu burger dans l'en-tête (panneau « Menu » : Découvrir le service public qui se
  déplie, Employeurs, Territoires, Actualités), connecté ou non.
- Menu flottant : Suivi des opportunités (valise), Offres (loupe), Alertes (cloche), Profil.
  L'onglet Profil ouvre la page « Mon espace » (validé par Alice) : carte d'identité, outils de
  carrière déjà ouverts en cartes (`PageOutilsCarriere` prop `section`), puis « Aide et
  informations » (ancien « Plus ») avec la déconnexion.
- « Explorer le site » retiré de l'accueil : le menu burger le remplace.
- Gardé sans qu'Alice le liste : « Se déconnecter » dans le menu « Espace candidat ».
- Vocabulaire (Alice) : « Recherches sauvegardées » partout, y compris l'onglet du bas ;
  « alerte » désigne l'action d'être prévenu pour une recherche sauvegardée. Picto cloche gardé
  faute de mieux.
- Page Recherches sauvegardées : titre, introduction, « Créer une recherche », « N recherches
  sauvegardées », puis les cartes. Sur téléphone, `EnTetePage` place désormais l'action sous
  l'introduction sur toutes les pages ; sur ordinateur, elle reste à droite du titre.

## Reprise de la version téléphone (30 décembre 2026)

Alice trouvait le téléphone désaligné de l'ordinateur. Elle garde le menu du bas et revient sur le
retrait de l'en-tête.

- En-tête compact sur téléphone, connecté ou non : logo et « Choisir le service public / Espace
  candidat » (au lieu de « CSPLab ») ; « Se connecter » à droite quand on est déconnecté.
- Menu du bas : Suivi des opportunités, Rechercher, Recherches sauvegardées, « Mon espace »
  (remplace « Profil »).
- Nouvelle page `variants/suivi/PageMonEspace.vue` : l'équivalent de la colonne de gauche sur
  ordinateur (carte d'identité avec « Voir mon profil », Outils de carrière), puis la liste
  « Plus » (À propos, Aide, Mentions légales, Se déconnecter), retirée du bas du profil.
  L'onglet reste actif sur le profil et les outils de carrière.
- `ColonneEspace` prend une prop `rubriques` (entrées du menu à afficher) ; sur téléphone, seule
  « Outils de carrière ».
- « Explorer le site » sous la recherche, connecté ou non ; `ListeLiens` accepte des sous-entrées
  (`enfants`) qui se déplient : « Découvrir le service public » → Concours, Métiers, Boîte à
  outils, comme le menu de l'en-tête sur ordinateur.

## Bouton « Mon espace candidat » dans l'en-tête (30 décembre 2026)

- Alice revient sur le retrait du menu : comme le bouton d'espace est dans l'en-tête, tout y reste.
- Déconnecté : le bouton s'appelle « Se connecter » (ordinateur et téléphone).
- Connecté (ordinateur) : « Mon espace candidat ▾ » ouvre un menu Suivi des opportunités,
  Recherches sauvegardées, puis Se déconnecter. Sur téléphone,
  le menu du bas fait ce travail.
- « Se déconnecter » retiré du bas du profil sur ordinateur (il est dans le menu).
- « Voir mon profil » reste dans la carte d'identité de l'accueil connecté : le profil n'est pas
  dans le menu demandé.
- « Tableau de bord » retiré du menu, à la demande d'Alice : il ouvrait le même écran que le
  suivi, puisque l'accueil connecté s'ouvre sur le suivi.
- Menu principal : « Découvrir le service public » se déplie sur Concours, Métiers, Boîte à
  outils (entrées sans destination dans le prototype).

## Harmonie entre les pages, inventaire des composants (30 décembre 2026)

Demande d'Alice : « une vraie harmonie entre les pages », mêmes boutons sur les mêmes structures,
et savoir quels composants ont été créés.

- Nouveau `shared/EnTetePage.vue` : titre, introduction et action de page facultative, posé sur
  Suivi des opportunités, Recherches sauvegardées, Outils de carrière et Profil. Mêmes tailles
  (titre 28 puis 32 px, introduction 16 puis 14 px), même position, 24 px avant le contenu.
  Action de page : un seul style, bouton tertiaire petite taille sans picto (choix d'Alice ;
  « Trouver une offre » était tertiaire grand format, « Créer une recherche » secondaire).
- Voir un document : bouton tertiaire « Voir » avec l'œil partout (le récapitulatif avait
  « Aperçu » en secondaire, l'onglet Documents « Voir » en tertiaire).
- Laissé tel quel, structure différente : « Nouveau message » en icône seule dans la liste des
  conversations sur ordinateur, avec libellé dans l'onglet Messages sur téléphone.

Composants du design system modifiés par ce prototype : `CspBadge` seulement (option `withIcon`).
Composants propres au prototype (dossier `shared/`), aucun n'est encore dans le design system :
bandeau Prototype (BasculeBarre), en-tête de page (EnTetePage), en-tête du site (EnTeteCandidat,
CandidateHeader), menu du bas (MenuBasMobile), colonne de l'accueil connecté (ColonneEspace),
liste de liens (ListeLiens), carte d'opportunité (CarteOpportunite), encart conversations
(EncartConversations), indicateurs d'étapes DSFR (EtapesDsfr, IndicateurEtapesDsfr), formulaire
de candidature (FormulaireCandidature, QuestionsQualification, FileDropzone, FranceConnectButton),
offre, documents et messagerie de la candidature (OffreCandidature, DocumentsCandidature,
MessagerieCandidature, ApercuConversation, FilMessages, RedactionMessage).

## Accueil connecté en deux colonnes, sur ordinateur (30 décembre 2026)

Sur le modèle de LinkedIn (capture partagée par Alice) et de sa maquette « Accueil espace
candidat » :
- Colonne de gauche (`shared/suivi/ColonneEspace.vue`) : bloc identité (initiales, nom,
  « Connecté avec FranceConnect », « Voir mon profil ») et bloc menu : Recherches sauvegardées,
  Suivi des opportunités, Outils de carrière.
- Colonne de droite : la rubrique choisie. « Suivi des opportunités » par défaut.
  `PageRecherchesSauvegardees.vue` (2 recherches fictives, « Créer une recherche », « Voir les
  offres », « Modifier » ; « N nouvelles offres », info principale de la carte, en badge
  « nouveau » sous le titre, sans icône comme les badges du suivi ; pas l'étiquette, réservée à
  d'autres usages) remplace l'écran vide des alertes ; `PageOutilsCarriere.vue` reprend
  « Analyse de CV » et « Conseils aux candidats », les uns sous les autres.
- Téléphone : l'onglet « Alertes sauvegardées » du menu du bas devient « Recherches
  sauvegardées » et ouvre la même page.
- Titres et introductions alignés sur « Suivi des opportunités » dans les trois rubriques et le
  profil : titre 28 px sur téléphone et 32 px sur ordinateur, introduction 16 px et 14 px, même
  position du titre.
- Pas encore traités : les offres suggérées (absentes du menu de la colonne), le menu du site
  (Accueil, Offres, Employeurs, Découvrir, Territoires, Actualités) et l'accueil non connecté.

## Un seul menu sur téléphone (30 décembre 2026)

Question d'Alice : comment garder les rubriques du site (Offres, Découvrir le service public,
Employeurs, Territoires, Actualités) sur téléphone sans en-tête ? Piste retenue pour test : un seul
menu, celui du bas, plutôt qu'un en-tête réduit avec « Menu » en plus (deux navigations à apprendre).
Le DSFR demande l'en-tête avec la Marianne sur un site public ; à valider avec Marion ou l'équipe
DSFR si l'espace candidat se comporte comme une appli (Alice cite l'appli AMI de la DINUM).

- « Rechercher des offres » : liste « Explorer le site » sous la recherche (4 rubriques).
- « Profil » : liste « Plus » en bas (À propos, Aide, Mentions légales, Se déconnecter).
- Liens en lignes (`shared/suivi/ListeLiens.vue`) ; seul « Se déconnecter » agit dans le proto.

## Bascule hors de Storybook, bouton « Réinitialiser » (30 décembre 2026)

- Écran ouvert seul (hors de Storybook) : « Téléphone » rouvre l'écran dans Storybook, seul à
  appliquer la taille téléphone. Avant, l'écran changeait mais restait en pleine largeur.
- Bouton « Réinitialiser » dans le bandeau : recharge l'écran, qui repart de son état de départ
  (déconnecté pour le proto complet, données du suivi d'origine).
- Bandeau sombre marqué « Prototype », pour voir où commence l'écran, surtout sur téléphone :
  sélecteur sur fond clair, et sur téléphone tout sur une ligne (bouton Réinitialiser en icône).

## Menu du bas sur téléphone, sans en-tête (30 décembre 2026)

- Menu du bas réduit à 4 entrées, toutes cliquables (`MenuBasMobile.vue`, prop `actif`, événement
  `aller`) : Suivi des opportunités, Rechercher des offres (l'accueil du site avec sa recherche),
  Alertes sauvegardées (`PageAlertes.vue`, écran vide à concevoir), Profil. « Mes offres
  sauvegardées » est retiré : elles sont dans l'onglet « Sauvegardées » du suivi.
- Téléphone, connecté : plus d'en-tête du site, le menu du bas le remplace. Il reste sur la
  recherche, mais pas sur l'offre (barre Postuler en bas ; retour par le fil d'Ariane « Offres »),
  la candidature ni une conversation. Sur ordinateur, rien ne change.
- Profil sur téléphone : lien « ← Retour au suivi des opportunités » retiré, le menu du bas suffit.

## Bandeau sur chaque écran, état plus compact (30 décembre 2026)

- Bandeau « Voir sur : Ordinateur / Téléphone » en haut de chaque écran des groupes Ordinateur et
  Téléphone (`shared/BasculeBarre.vue`, ajouté par un décorateur des deux fichiers de stories) : il
  ouvre le même écran dans l'autre groupe (le proto complet pour « Conversation non lue », qui
  n'existe que sur téléphone). Masqué dans « Aperçu ordinateur et téléphone ». Storybook se
  recharge au changement, quelques secondes.
- Indicateur d'état plus compact (106 → 65 px) : « État de la candidature : » et l'état sur une
  ligne, marges réduites, barre de 6 px au lieu de 8.

## Pièce non fournie, « Déjà postulé », état au-dessus des onglets (30 décembre 2026)

- Récapitulatif : une pièce non fournie est une simple ligne grise (« Lettre de motivation : non
  fournie »), sans cadre ni icône, pour ne pas ressembler à un document fourni.
- Offre (plateforme) : après l'envoi, le bouton devient « Déjà postulé », désactivé, dans l'encart
  comme dans la barre du bas sur téléphone ; la mention FranceConnect disparaît alors
  (`dejaPostule` sur `PageOffre.vue`, calculé dans `EspaceSuivi.vue`).
- Candidature : l'état (indicateur d'étapes du DSFR) passe au-dessus des onglets, visible quel que
  soit l'onglet ; l'encart des candidatures externes prend sa place.

## Notification après la connexion FranceConnect (30 décembre 2026)

Demande d'Alice : un retour visible après la connexion, même simulée. Dans « Postuler », la
connexion FranceConnect affiche une notification de succès « Vous êtes connecté » (`useToast`,
`CspToaster` autour de `EspaceSuivi.vue`), en haut à droite sur ordinateur, en haut sur téléphone.

## Choix d'Alice sur les retours de Marion, bascule ordinateur / téléphone (30 décembre 2026)

- Modale gardée (« plus moderne », la candidature reste en arrière-plan) ; « Étape X sur N » gardé.
- Cartes : la date seule (« hier », « 12 décembre »), « Dernière activité » reste pour les lecteurs
  d'écran. Les candidatures externes gardent « Envoyée : … ».
- Encart « N conversations non lues » : il passe le tri sur « Conversations non lues » au lieu
  d'une « Vue filtrée » qui n'existe pas dans l'application.
- Documents : plus de « Remplacer » ni « Supprimer » (`remplacerPiece` et `supprimerPiece`
  retirés de `suiviMock.ts`).
- Candidature externe : l'encart passe au-dessus des onglets.
- Questions : `CspSegmentedControl` Oui / Non, comme les pièces demandées de la création d'offre.
- Modale de candidature : les boutons restent collés en bas de la modale (style non scopé dans
  `CandidatureOffre.vue`).
- Nouvelle story « Aperçu ordinateur et téléphone » (`variants/BasculeAppareil.vue`) : choix de
  l'appareil et de l'écran, la story du groupe Ordinateur ou Téléphone affichée en pleine largeur
  ou dans un cadre de téléphone de 390 × 844, sans passer par le menu de Storybook.

## Retours de Marion, corrections simples (30 décembre 2026)

Retours de Marion (PDF du 30 décembre), triés avec Alice ; les corrections simples sont faites :

- Confirmation après « Postuler » : boutons « Fermer » et « Voir ma candidature », qui ouvre la
  candidature dans le suivi (D4).
- Menu du compte : « Suivi des opportunités » ajouté au-dessus de Profil (D5).
- Candidatures faites hors de la plateforme (D8) : « Rédacteur juridique » par mail et « Chargé
  d'études statistiques » sur un site externe (`canal` et `contactExterne` dans `suiviMock.ts`).
  Badge « Envoyée par mail » / « Sur un site externe », date d'envoi au lieu de la dernière
  activité ; dans le panneau, seul l'onglet Offre, avec un encart qui dit où se fait le suivi.
  Elles comptent dans « Envoyées ».
- Récapitulatif (D3) : trois parties (Coordonnées, Documents, Questions) avec « Modifier », qui
  ouvre l'étape et remplace le bouton principal par « Revenir au récapitulatif » ; « Aperçu »
  sur chaque document, dans une modale (aperçu factice).
- « Vérifier » devient « Voir le récapitulatif » ; 7 questions, le maximum actuel (D2). Oui / Non
  côte à côte pour gagner de la hauteur.
- Téléphone : texte des messages en 16 px (M7) ; sur l'offre, « Postuler » fixé en bas de l'écran
  et l'encart passe sous le contenu (M2).

## Mise à jour sur main (29 décembre 2026)

Le prototype reprend les 85 nouveautés de `main` depuis le 21 décembre, dont le ménage de Lucas
dans le design system (retrait de Tailwind au profit d'un reset CSS, stories des composants
réorganisées). Aucun fichier du prototype n'a bougé ; proto complet vérifié sur ordinateur et
téléphone, sans erreur.

## Écrans rangés par appareil (21 décembre 2026)

Demande d'Alice : séparer les écrans téléphone des écrans ordinateur. `EspaceCandidat.stories.ts`
devient `EspaceCandidatOrdinateur.stories.ts` (« Prototypes/Espace candidat/Ordinateur ») et
`EspaceCandidatTelephone.stories.ts` (« Prototypes/Espace candidat/Téléphone », taille des
maquettes réglée pour tout le groupe). Les liens directs changent : `…-ordinateur--proto-complet`,
`…-téléphone--proto-complet`, etc.

## Postuler en modale, bouton à trois états, suivi en panneau seul (21 décembre 2026)

Demandes d'Alice :
- Bouton « Postuler » de l'offre (`variants/offre/PageOffre.vue`, prop `modeCandidature`) :
  « Postuler » sur la plateforme ; « Postuler » avec picto lien vers un site tiers (ne mène
  nulle part dans le proto) ; « Postuler par mail » avec picto mail, qui ouvre une modale avec
  l'adresse et un bouton « Copier ». Stories « Offre — postuler sur la plateforme / sur un site
  tiers / par mail ».
- Candidature en modale (`variants/suivi/CandidatureOffre.vue`), pleine page sur téléphone :
  titre « Postuler à … », organisme et localisation, indicateur d'étapes DSFR standard
  (`shared/suivi/EtapesDsfr.vue` : « Étape X sur 4 », nom, barre, « Étape suivante »), contenu,
  boutons. Les options pleine page et panneau sont retirées.
- Étapes (`shared/suivi/FormulaireCandidature.vue`, données dans `data/candidature.ts`) :
  Coordonnées (connexion FranceConnect si besoin, puis nom, prénom, mail, téléphone et
  localisation facultative, préremplis et modifiables) « Suivant » ; Documents « Suivant » ;
  Questions obligatoires « Vérifier » ; Récapitulatif « Postuler ».
- Suivi : seule la version avec la candidature en panneau est gardée (`miseEnPage` vaut
  `'onglets'` par défaut, stories de la version « sections » retirées ; ses composants ont ensuite
  été retirés). Cartes de candidature à deux zones de clic : le haut ouvre
  le panneau sur l'onglet Offre, « N conversations non lues » sur l'onglet Messages.
- FranceConnect est obligatoire pour postuler (Alice) : sous « Postuler », « La connexion avec
  FranceConnect est obligatoire pour candidater » ; même mention sur la page de connexion du
  proto complet (`fcObligatoire` sur `PageConnexionMobile.vue`).
- Ménage (21 décembre) : retrait du code de la version « sections » (`DetailCandidature.vue`,
  `PanneauConversations.vue`, `EtatCandidature.vue`, prop `miseEnPage`). Les formats pleine page
  et panneau de la candidature étaient déjà retirés. Les itérations de septembre (stories
  « Espace candidat mobile » et « desktop, itération précédente ») et leurs composants sont
  ensuite retirés à la demande d'Alice ; elles restent consultables à l'étiquette git
  `archive/proto-espace-candidat-2026-12-21`.

## Parcours global : connexion et menu du compte (19 décembre 2026)

Demande d'Alice : au clic sur « Mon espace candidat », la page de connexion ; une fois connecté,
le bouton devient « Nom Prénom » avec un chevron et un menu Profil, Se déconnecter.

- Prop `connecte: false` sur `EspaceSuivi.vue` : le parcours démarre déconnecté sur une page offre
  (`variants/offre/PageOffre.vue` sans son ancien en-tête). « Mon espace candidat » ouvre la
  connexion (`variants/mobile/PageConnexionMobile.vue` sans la marque CSPLab), FranceConnect ou
  adresse et mot de passe ; la connexion mène au suivi des opportunités, avec la candidature en
  panneau. Stories « Proto complet » (ordinateur et téléphone), en tête de `Prototypes/Espace candidat/Écrans` : le lien unique du parcours, à ouvrir en plein écran (demande d'Alice, 19 décembre).
- `shared/suivi/EnTeteCandidat.vue` : connecté, « Jean Dapel » et un chevron ouvrent un
  `CspDropdownMenu` (Profil, Se déconnecter). Sur téléphone, le même menu en haut à droite ;
  déconnecté, un bouton « Espace candidat ».
- « Se déconnecter » ramène à la page offre, déconnecté.
- « Profil » ouvre `variants/suivi/PageProfil.vue`, simple, sur le modèle de « Mon profil » de
  l'ATS (capture d'Alice) : fil d'Ariane, « Mon profil » et sa description, à gauche les
  informations personnelles en lecture seule (nom, prénom, courriel) issues de FranceConnect, à
  droite un encart « En savoir plus sur FranceConnect ». Pas d'équivalent de « Mes organismes ».
  Le cas d'une connexion par adresse et mot de passe (informations modifiables) reste à voir.
- Déconnecté, le proto complet part de l'accueil de Choisir le service public
  (`variants/suivi/PageAccueilPublic.vue`, demande d'Alice) : accroche, recherche d'offres,
  actualités, encart étudiants, d'après l'accueil en ligne ; les photos sont remplacées par des
  aplats. « Rechercher » mène à la page offre (pas de liste de résultats dans le proto).
- La page offre est celle de septembre (mise en page de l'époque). Son fil d'Ariane est
  « Offres › intitulé de l'offre » (demande d'Alice) ; « Offres » ramène à l'accueil.
- Sur l'offre et la candidature, l'entrée « Offres » du menu principal est en surbrillance, pas
  l'accueil (demande d'Alice). « Postuler » ouvre la candidature en une seule modalité
  (`variants/candidature-unique/CandidatureUnique.vue`, sous l'en-tête du site grâce à
  `sansEnTete`) ; fermer la pop-in « Candidature envoyée » ramène à l'offre.
- « Postuler » suit l'ordre demandé par Alice (19 décembre) : connexion FranceConnect, documents
  (CV obligatoire, lettre facultative), questions toutes obligatoires, récapitulatif et bouton
  « Postuler » (`shared/suivi/FormulaireCandidature.vue`, cadre dans
  `variants/suivi/CandidatureOffre.vue`). FranceConnect connecte aussi à l'espace candidat : déjà
  connecté, le formulaire s'ouvre sur les documents. Après la confirmation, retour à l'offre,
  connecté. Ce parcours remplace `CandidatureUnique` dans le proto complet (les anciennes stories
  de candidature restent inchangées).
- Format panneau : même largeur que le panneau de candidature du suivi (largeurs de l'ATS),
  demande d'Alice ; c'est cette option qui est partagée à Marion.
- La candidature envoyée rejoint le suivi (demande d'Alice) : `ajouterCandidatureEnvoyee` dans
  `data/suiviMock.ts` l'ajoute en tête, statut « Envoyée », dernière activité aujourd'hui, avec le
  CV (et la lettre si elle est jointe). Son onglet Offre reprend le contenu de la page offre.

## Page d'une candidature en onglets, comme l'ATS (19 décembre 2026)

Demande d'Alice : une autre projection de la page, avec la même structure que les pages de l'ATS.
Prop `miseEnPage: 'onglets'` sur `EspaceSuivi.vue`, composant `variants/suivi/DetailCandidatureOnglets.vue`.

- En-tête : titre (intitulé), puis badge de statut et métadonnées (`CspMetaList` : employeur, date
  de candidature). Fil d'Ariane sur ordinateur, « Retour à mes candidatures ».
- Onglet Offre (`shared/suivi/OffreCandidature.vue`) : l'offre avec les rubriques de la page offre
  (description, missions, profil, informations pratiques) et le lien « Voir l'offre sur Choisir le
  service public ». Contenu générique (`detailOffre` dans `suiviMock.ts`).
- Onglet Documents (`shared/suivi/DocumentsCandidature.vue`) : les pièces de la candidature, puis
  celles envoyées dans les messages, avec Voir, Remplacer et Supprimer (confirmation). Remplacer ou
  supprimer change aussi la pièce dans la conversation. Les pièces de la candidature restent en
  lecture seule (confirmé par Alice le 19 décembre).
- Onglet Messages : sur ordinateur, la messagerie en deux colonnes de l'onglet Messages du panneau
  de candidature de l'ATS (`CandidatureMessagesView.vue`), avec « Sélectionnez une conversation »
  tant qu'aucune n'est ouverte. Sur téléphone, la liste des conversations, qui s'ouvrent en pleine
  page ; le retour ramène sur l'onglet Messages. Pastille sur l'onglet tant qu'une conversation est
  non lue, comme dans l'ATS.
- Sur ordinateur, cette version s'ouvre dans un panneau par-dessus le suivi des opportunités
  (demande d'Alice, 19 décembre), comme le panneau de candidature de l'ATS : titre, badge et
  métadonnées dans l'en-tête du panneau, mêmes largeurs que l'ATS (`PanneauCandidature.vue`). La
  liste reste derrière et se met à jour (conversations lues, encart). Story « Suivi — candidature en
  panneau ». Sur téléphone, elle reste en pleine page.
- Indicateur d'étapes : aucun composant `Csp*` ne le couvre (le DSFR en a un, « Indicateur
  d'étapes »). `shared/suivi/EtatCandidature.vue` est propre au prototype, comme
  `shared/CandidatureStepper.vue` pour le dépôt : manque `CspStepper` déjà relevé plus bas.
- Indicateur d'étape de l'onglet Offre : l'« Indicateur d'étapes » du DSFR, retenu par Alice
  (19 décembre) après un test face à la carte d'état. `shared/suivi/IndicateurEtapesDsfr.vue` :
  fin contour pour l'intégrer à la page, « État de la candidature » à la place de « Étape 2 sur
  3 » (l'étape reste lue par les lecteurs d'écran), nom de l'étape, barre en trois segments, sans
  « Étape suivante ». La feuille de style DSFR n'est pas installée dans le dépôt (seuls ses
  jetons le sont) : le rendu de `fr-stepper` est reproduit avec ces jetons.
- La messagerie en deux colonnes est sortie du panneau « Mes conversations » dans
  `shared/suivi/MessagerieCandidature.vue`, partagée par les deux projections.
- Onglet Offre, dans l'ordre demandé par Alice (19 décembre) : indicateur d'étape
  (`EtatCandidature.vue`, toute la largeur), titre « Détail de l'offre » avec le lien vers l'offre
  aligné à droite, métadonnées (employeur, lieu, date limite), séparateur, puis le contenu de
  l'offre. Il reprend les rubriques de l'aperçu candidat du proto création d'offre (`ApercuCandidat.vue` de `proto/creation-offre`) :
  présentation, Vos missions, Votre profil et compétences avec leur niveau, Conditions. « Pour
  candidater » et « Je candidate » sont retirés puisque la candidature est faite. L'employeur se
  répète avec l'en-tête du panneau.

## Page d'une candidature et conversations (18 décembre 2026)

D'après les maquettes Figma `83:3034` et `87:4043` (candidature avec et sans conversation),
`183:8739` (panneau des conversations), `15:254`, `87:3983` et `102:2506` (téléphone).

- `variants/suivi/EspaceSuivi.vue` enchaîne les écrans : liste, puis candidature, puis
  conversations. Les cartes de la liste s'ouvrent.
- Page d'une candidature (`DetailCandidature.vue`) : état en trois étapes (Envoyée, En cours
  d'examen, Finalisée), conversations, pièces déposées, lien vers l'offre.
- Ordinateur : les conversations s'ouvrent dans un panneau large (`PanneauConversations.vue`,
  `CspDrawer` en taille `full`), la liste à gauche, le fil à droite. Téléphone : une page par
  conversation (`PageConversation.vue`), la zone de réponse fixée en bas.
- Ouvrir une conversation la marque comme lue : l'encart, les cartes et la page suivent. Un message
  envoyé met à jour la dernière activité, et la candidature remonte en tête de liste.
- Rédaction (`shared/suivi/RedactionMessage.vue`), en réponse à la question de Marion (« ça
  ressemble à quoi quand on rédige ? ») : champ « Votre message », « Joindre un fichier » (PDF, DOC,
  DOCX, ODT, JPG, PNG), Annuler, Envoyer. Pas de statut de lecture des messages du candidat.
- Le candidat peut ouvrir une conversation (commentaire d'Alice du 12 novembre, de Marion du
  13 novembre) : « Nouveau message » sur la page, icône dans le panneau, bouton « Envoyer un
  message » quand il n'y a encore aucune conversation. Un objet puis le message.

Choix faits ici, à valider :

- En-tête : celui de la liste partout. La maquette du détail a un en-tête réduit au nom du
  candidat, sans menu du site.
- Fil d'Ariane « Suivi des opportunités › intitulé » : le suivi est l'accueil (Alice, 19 décembre ; la
  maquette dit « Mes candidatures »). Section
  « Offre d'emploi » (maquette sans message) plutôt que « Toutes les informations ».
- Candidat nommé Jean Dapel partout (les maquettes mélangent Jean Dapel et Camille Dupont).
  Tailles de fichier réalistes (1,1 Mo au lieu de 11 Mo).
- Le menu « … » d'une conversation dans le panneau n'est pas monté : son contenu n'est pas défini.
- Ouverture d'une conversation par le candidat : Alice préfère la limiter (18 décembre). Comme le
  propose la spec, seulement à partir de l'étape d'entretien (`entretien` dans les données ; seule
  la candidature à la Préfecture de la Gironde y est). Avant, ni « Nouveau message » ni bouton
  « Envoyer un message » sur une candidature sans conversation. Répondre reste toujours possible.
- Pas d'échec d'envoi ni de « Réessayer » (montés dans le prototype mobile de septembre).

## Date sur les cartes, panneau « Filtres » retiré (18 décembre 2026)

Décisions d'Alice sur les deux points ouverts :

- Chaque carte affiche sa date : « Dernière activité : hier » pour une candidature, « Sauvegardée :
  aujourd'hui » pour une offre. La dernière activité suit la spec « espace candidat » : dépôt,
  changement de statut candidat, message reçu ou envoyé, retrait. « Aujourd'hui » est figé au
  17 décembre 2026 (`MAINTENANT_SUIVI`).
- Le tri s'appelle « Dernière activité » (par défaut) ou « Conversations non lues ».
- Plus de bouton ni de panneau « Filtres ». Seul l'encart filtre la vue ; l'étiquette « Vue
  filtrée » permet de revenir à toute la liste.

Écarts entre la spec « espace candidat » (PDF partagé par Alice le 18 décembre) et les maquettes
Figma de novembre. Alice tranche le 18 décembre : les maquettes font foi. Reste ouvert le dernier point.

- Liste : la spec veut les candidatures seules, les « Terminées » repliées en bas ; les maquettes
  ont les offres sauvegardées et des onglets d'états.
- Statuts : la spec dit Reçue, En cours d'examen, Non retenue, Retenue, Offre close, Désistement ;
  les maquettes disent Envoyée, Proposition d'embauche, Retirée.
- Menu du bas : la spec n'en veut pas ; les maquettes en ont un.
- Le candidat qui ouvre lui-même une conversation : « à trancher » dans la spec, peut-être
  seulement à partir de l'entretien.

## Onglets, encart, tri et filtres dans la liste (17 décembre 2026)

Alice garde l'option A (tout au même endroit). L'option B et la colonne d'états sont retirées du
code ; elles restent dans le commit `5692d0493`.

- États en onglets (`CspTabs`), sur ordinateur et téléphone, où ils défilent. Ils remplacent la
  colonne et les pastilles des maquettes. Les compteurs restent les totaux quand la vue est filtrée.
- Encart « Vous avez N conversations non lues » (`shared/suivi/EncartConversations.vue`), repris de
  l'encart « À faire » de « Mes offres d'emploi » (`offre-sans-autorisation`). Au clic : onglet
  « Toutes », filtré. Il disparaît quand tout est lu.
- « Trier par » : les plus récentes (par défaut) ou conversations non lues d'abord.
- « Filtres » garde son seul choix et apparaît aussi sur téléphone. Filtre actif : « Vue filtrée »
  et une étiquette à retirer, comme dans « Mes offres d'emploi ».

À préciser : l'encart ne compte pas les conversations des candidatures archivées (aucune non lue
dans les exemples). Les cartes n'affichent pas la date sur laquelle porte « Les plus récentes ».

## Liste du suivi d'après les maquettes Figma (17 décembre 2026)

Source : fichier Figma « Espace candidat », page du même nom (`bsMmtYXaKv8aHIsR0xVLgS`, écrans
`124:2337` ordinateur et `26:69` téléphone ; `183:8442` pour le filtre actif).

- Un seul composant, `variants/suivi/SuiviCandidatures.vue`, adapté à la largeur : sous 48em,
  pastilles et menu flottant ; au-dessus, en-tête du site et colonne d'états.
- Option A : offres sauvegardées et candidatures dans la même liste. Option B : candidatures
  seules, « Nouveaux messages » puis « Autres candidatures » (commentaire de Marion, 13 novembre).
- « Offres » ajouté au menu du bas (commentaire d'Alice, 18 novembre), avec l'icône de la piste
  de menu `26:504`.

Écarts entre maquettes, et choix faits ici :

- Catégories : l'ordinateur a « Sauvegardées » et « Proposition d'embauche », le téléphone a
  « Finalisées ». Celles de l'ordinateur servent partout.
- Titre : « Suivi des opportunités » sur ordinateur, « Suivi des candidatures » sur téléphone.
  Ici, A prend le premier et B le second, quelle que soit la largeur.
- Les maquettes comptent une candidature envoyée et trois archivées sans les montrer : cartes
  complétées avec les exemples de `espaceMock.ts`.
- Filtres : les maquettes montrent « Filtres (1) » sans son contenu. Le panneau n'a que « Avec une
  conversation non lue ». Le bouton est absent sur téléphone, comme dans la maquette.

À trancher ou à faire :

- Les cartes n'ouvrent encore rien (détail et conversations : étape suivante).
- Connexion : FranceConnect seul (commentaire du 2 décembre) ou aussi courriel et mot de passe.
- Candidature sans compte : règle voulue ou problème à éviter, à clarifier ; parcours 1 inchangé.

Composant partagé modifié : `CspBadge` reçoit `withIcon` (vrai par défaut), pour un badge coloré
par `type` sans icône, comme dans les maquettes. Aucun badge existant ne change.

Manques du design system : en-tête public et navigation du site, menu bas mobile, pastilles de
filtre à sélection claire (`CspTag` sélectionné est bleu foncé avec une coche).

## Espace connecté refondu sur la spec « strict nécessaire » (24 septembre 2026)

L'espace connecté du parcours 2 est reconstruit à partir de la spec produit fournie par Alice
(objectifs candidat, accès, liste, détail, conversation, statuts, retrait, compte). Le parcours 1
(candidater sans compte) est inchangé. Les écrans précédents de l'espace connecté (actions à
effectuer, timeline d'étapes, onglet Documents, pastilles d'action) sont supprimés : la spec les
exclut volontairement (« strict nécessaire », le statut candidat ne révèle pas les étapes internes).

### Ce qui est implémenté (stories `Prototypes/Espace candidat mobile`)

- **0B** connexion → espace → déconnexion ; **0C** lien « nouveau message » d'un courriel :
  connexion puis arrivée directe dans la conversation (pile [liste, détail, conversation]).
- Connexion : FranceConnect (bouton mis en avant) ou email + mot de passe ; « Mot de passe
  oublié ? » (envoi d'un lien par courriel, confirmation neutre) ; déconnexion qui mentionne
  aussi FranceConnect quand la session en venait.
- En-tête permanent : logo, pastille des non lus (total des messages non lus), compte. Pas de
  barre de navigation basse.
- Mes candidatures : « En cours » puis « Terminées » repliée ; tri par dernière activité ;
  carte = intitulé, organisme, statut, non lus, dernière activité ; états vides.
- Détail : page unique, dans l'ordre de la spec ; « L'offre » et « Pièces déposées » repliées.
- Conversation : fil ancien → récent, défilement auto, réponse fixée en bas, « Joindre » (photo /
  photothèque / fichiers via de vrais `<input type=file>`, `capture` pour l'appareil photo),
  plusieurs pièces avec aperçu et suppression, formats PDF/DOC/DOCX/ODT/JPG/PNG, échec d'envoi
  avec conservation du contenu et « Réessayer ».
- Retrait : lien réservé aux candidatures en cours, panneau du bas, « Cette action est
  définitive. », motif facultatif ; statut → Retirée, bascule en Terminées, événement au journal
  (`journal` dans l'état, non affiché : c'est côté ATS).
- Mon compte : nom/prénom verrouillés si FranceConnect, mail toujours verrouillé, téléphone
  modifiable, mot de passe modifiable uniquement pour un compte « formulaire ».

Contrôles Storybook sur 0B et les écrans isolés : jeu de données (complet / sans terminées /
vide), mode de connexion, « simuler un échec d'envoi » (première tentative seulement).

### Nouveaux composants (manques du DS)

- **`MobileBottomSheet.vue`** — panneau modal qui monte du bas. Ni `CspDialog` (centré) ni
  `CspDrawer` (gauche/droite) n'ont d'ancre basse. Construit sur Reka Dialog avec les mêmes
  tokens ; piste d'intégration : ajouter `side="bottom"` à `CspDrawer`.
- `EspaceHeader`, `CandidatureListCard`, `StatutCandidatBadge` (badge = `CspBadge`, mêmes
  sémantiques que la doctrine du pipeline recruteur), `RetourLien`.

### Points de la spec à trancher / incohérences relevées

- **Ouvrir une conversation côté candidat** (marqué « à trancher ») : non implémenté, le
  prototype ne permet que de répondre aux fils ouverts par l'équipe.
- **« Retirée » vs « Désistement »** : la table des statuts dit « Désistement », la section
  retrait dit « Retirée ». Le prototype affiche « Retirée » (phrase : « Vous avez retiré cette
  candidature. »).
- **« Offre close » vs « Offre archivée »** : idem, « Offre close » retenu.
- **« Retenue » classée dans Terminées** (spec section 2) alors qu'elle dit « L'équipe vous
  contactera » : une candidature retenue avec message non lu apparaît donc dans Terminées.
- **Liens de création d'espace** : la spec d'accès ne prévoit que la connexion ; le lien
  « Créer mon espace candidat » de la page connexion a été retiré (il reste dans le pop-in de
  succès du parcours 1, non relié à un écran). À confirmer.
- « L'offre, repliée : lieu, type de contrat, catégorie, puis la description » : interprété
  comme un pli fermé qui, ouvert, montre les trois faits puis la description.
- Repostuler après un retrait, et le comportement côté ATS du retrait : « à creuser », non traité.
- Les pièces jointes n'ont ni limite de taille ni antivirus dans le prototype.

## Refonte mobile-first (17 septembre 2026)

Refonte structurelle demandée par Alice : mobile-first, deux parcours strictement indépendants
(candidater sans compte / suivre avec un compte facultatif). Vit dans une nouvelle story
Storybook **`Prototypes/Espace candidat mobile`** (fichier
`EspaceCandidatMobilePrototypes.stories.ts`), avec ses propres composants dans
`variants/mobile/` et `shared/mobile/`. L'itération desktop précédente est conservée telle
quelle sous **`Prototypes/Espace candidat (desktop, itération précédente)`** pour comparaison,
mais n'est plus le fil actif.

### Nouveaux composants mobiles (candidats à l'intégration DS)

- **`MobileTopBar.vue`** — en-tête compact avec flèche retour, remplace `CandidateHeader` dans
  les écrans en pile (offre, candidature, détail).
- **`MobileStepProgress.vue`** — « Étape 2 sur 4 — CV et lettre » + barre de progression fine.
  Remplace le stepper à cercles numérotés (`CandidatureStepper`), illisible sous ~400px.
- **`MobileFlowShell.vue`** — assemble top bar + progression + contenu scrollable + CTA sticky
  plein écran en bas. Remplace `CandidatureFlowShell` pour le parcours sans compte.
- **`MobileFileField.vue`** — zone de dépôt de fichier pensée tactile (gros bouton "Ajouter un
  fichier", puis "Remplacer"/"Supprimer" explicites). Remplace `FileDropzone` (pensé souris/
  drag-and-drop) pour ce parcours.
- **`ConfettiBurst.vue`** — petit effet confettis CSS (pas de librairie ajoutée) pour la pop-in
  de succès festive. Respecte `prefers-reduced-motion`.
- **`FranceConnectButton.vue`** — approximation du bouton FranceConnect (le vrai composant/la
  vraie charte n'existent pas dans ce DS ni ailleurs dans le repo — recherché, rien trouvé).
  À remplacer par le composant officiel si un jour disponible.

Manques DS confirmés par cette refonte : toujours pas de `CspStepper`/`CspTimeline` génériques,
ni de composant d'upload de fichier dans `components/base/`.

### Correction de navigation (retour d'Alice après premier test — écrans depuis remplacés, voir la section du 24 septembre)

Première version de l'espace connecté : barre d'onglets basse à 4 entrées (Candidatures /
Messages / Documents / Profil). Retour d'Alice : il n'y a qu'une seule vraie clé d'entrée,
« Mes candidatures » — Messages et Documents ne sont pas des sections globales, ce sont des
informations *associées à une candidature précise*. Corrigé :

- Plus de barre d'onglets. Navigation en pile (accueil → détail → conversation/documents,
  retour = dépiler), une icône profil dans l'en-tête de l'accueil plutôt qu'un 4ᵉ onglet.
- `ConversationsMobile.vue` et `DocumentsMobile.vue` ne montrent plus une liste globale
  ("toutes mes conversations/documents") : ils prennent un `candidatureId` obligatoire et
  n'affichent que ce qui concerne cette candidature. Ce sont maintenant des écrans qu'on
  atteint uniquement depuis la fiche d'une candidature (ou un raccourci direct depuis une
  action à effectuer, qui cible aussi une candidature précise).
- Le pop-in de succès du parcours 1 dit maintenant « Terminer et retourner sur l'offre »
  (au lieu de « Continuer sans créer de compte ») et ramène effectivement à l'écran offre.

### Décision technique importante : container queries, pas media queries, pour les cartes réutilisées

`ActionRequiseCard.vue` (bouton qui débordait sur mobile) utilise maintenant
`container-type: inline-size` + `@container` plutôt que `@media (min-width: …)`. Raison : cette
carte est réutilisée à l'intérieur d'un conteneur de largeur fixe (colonne mobile de ~390px,
y compris quand elle est affichée sur un écran desktop large). Une media query réagit à la
largeur de la *fenêtre*, pas à celle du conteneur parent — elle se serait déclenchée à tort sur
grand écran alors que la carte reste étroite. Réflexe à garder pour tout composant partagé
entre un contexte pleine largeur et un contexte colonne étroite.

### Données

Les 4 candidatures mock couvrent exactement les 4 états demandés : envoyée sans action
(Instructeur·rice, Préfecture de la Gironde), entretien proposé avec action (Chargé·e de
mission innovation numérique — qui porte aussi la seule demande de document du prototype),
message non lu avec action (Chef·fe de projet SI), en cours d'étude sans action (Responsable
RH). Un « document à fournir » n'est volontairement pas remonté séparément comme action tant
qu'une candidature porte déjà une action prioritaire (éviter 2 pastilles concurrentes sur la
même carte) — reste visible et actionnable dès qu'on ouvre l'onglet Documents.

Une offre externe (`offreExterne`, Conseil régional de Bretagne) a été ajoutée pour tester le
cas "redirection vers un site partenaire" du CTA de la page offre.

## Composants créés pour ce prototype (candidats à l'intégration)

Aucun composant `Csp*` existant ne couvrait ces besoins. Fragments montés dans `shared/`,
à discuter pour une éventuelle promotion en composants `Csp*` du design system :

- **`CandidatureStepper.vue`** — stepper horizontal numéroté (info bulle courante, coche sur
  les étapes faites). Réutilisable pour tout parcours multi-étapes candidat. Manque côté DS :
  `CspStepper`.
- **`EtapesTimeline.vue`** — timeline verticale (fait / en cours / à venir) pour le détail d'une
  candidature. Manque côté DS : `CspTimeline`, avec un statut à 3 valeurs générique.
- **`EtapesResume.vue`** — version compacte horizontale de la même donnée (chevrons), utilisée
  sur les cartes du tableau de bord. Partage le type `EtapeTimeline` avec la timeline verticale.
- **`ActionRequiseCard.vue`** — carte d'alerte "Action requise" avec icône, libellé et CTA.
  Proche d'un `CspCallout` mais avec une mise en page carte + bouton ; à voir si on étend
  `CspCallout` (slot d'action) plutôt que de garder un composant séparé.
- **`FileDropzone.vue`** — zone de dépôt de fichier (drag & drop + sélection), état "fichier
  déposé" avec retrait. Manque côté DS : `CspFileUpload`.
- **`CandidateHeader.vue`** — en-tête public/connecté, volontairement différent de
  `CspAppShell` (pas de sidebar) : l'espace candidat doit se sentir plus léger qu'un outil
  interne. Décision UX, pas une lacune du DS.
- **`CandidatureStepper.vue` + `CandidatureFlowShell.vue`** — le shell factorise l'en-tête, le
  stepper et les boutons Retour/Continuer communs aux 3 parcours de candidature.
- **`CandidatureCard.vue`** — carte de candidature du tableau de bord (poste, organisme, badge de
  phase, résumé d'étapes, prochaine échéance). Combine `EtapesResume` et `CspBadge`.

## Note technique

Les données mock mutées par l'interaction (messages lus, document déposé, action traitée) sont
enveloppées dans `reactive()` (`data/candidatMock.ts`) — un tableau JS "plat" ne déclenche pas
les recomputations Vue quand on mute ses éléments. Sans ça, le badge de messages non lus et le
statut des documents ne se mettaient pas à jour après une action candidat.

## Décisions UX prises pendant le prototypage

- Page offre : un seul mode de candidature traité ("Postuler" ouvre la candidature dans
  l'outil) — la redirection vers un site partenaire a été écartée du périmètre de cette
  session à la demande d'Alice, à retraiter plus tard si besoin.
- Les 3 parcours de candidature (CV / Compte / Formulaire) partagent le même `CandidatureStepper`
  pour rester comparables.
- **Pivot** : Alice a ensuite demandé une piste alternative avec une modalité unique de
  candidature (`variants/candidature-unique/CandidatureUnique.vue`) : un seul formulaire en
  4 étapes (informations, pièces jointes CV + lettre de motivation facultative, questions,
  récapitulatif), confirmation en pop-in plutôt qu'en écran plein. Les deux approches
  coexistent comme stories comparables (« 0. Scénario principal » = modalité unique,
  « 0bis. Variante » = choix entre 3 modes) — à trancher avec l'équipe.
- Le pop-in de succès réutilise directement `CspDialog` du design system, sans aucun
  composant supplémentaire à créer — bon signal que le DS couvre déjà ce besoin.

## Limite connue du prototype

Storybook isole chaque écran dans sa propre story : sans montage explicite d'un composant
« parcours » (comme `ParcoursComplet.vue` / `ParcoursCandidatureUnique.vue`), cliquer sur un
CTA ne mène nulle part. Les stories `0.` et `0bis.` existent précisément pour offrir un
parcours cliquable de bout en bout ; les autres stories restent des écrans isolés, utiles
pour comparer des variantes mais pas pour tester un enchaînement.

## Suite proposée

- Décision d'équipe sur la promotion des composants ci-dessus dans `components/base/`.
- Si le sujet "site partenaire" revient, prévoir une session dédiée à l'ambiguïté du CTA
  "Postuler" (interne vs externe).
- Trancher entre les deux approches de candidature (modalité unique vs choix entre 3 modes)
  avant d'aller plus loin sur ce point précis.
