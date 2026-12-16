# Proto « Offres avec autorisation »

Copie du proto « Offres sans autorisation (MVP) » le 11/12/2026, qui reste tel quel à côté. Sources : doc PO « Création
manuelle des offres » (section 4, offre avec autorisation), synthèse des entretiens SPM et MSO (octobre 2026), champs du
formulaire DAR actuel (SPM), échange Denis / Nicolas A. du 24/08/2026 (« une DAR est presque un brouillon d'offre »).

## Principe retenu (Alice, 11/12/2026)

Une liste de champs, le **socle**, est nécessaire pour demander l'autorisation. Tant qu'il n'est pas rempli, la demande est
impossible ; une fois rempli, le demandeur choisit : demander tout de suite, ou finir toute l'annonce d'abord.
Socle (doc PO) : intitulé, catégorie, métier, statut du poste, date de vacance (si le poste est vacant ou susceptible de
l'être), nombre de postes, motif de recrutement.

## Alignement et retours du 16/12/2026 (PDF « retours-offre-avec-autorisation-2 »)

Le proto reprend les changements faits dans « Offres sans autorisation » depuis la copie du 11/12 : service retiré du
tableau, étape « Mode de candidature », étapes masquées hors ATS, adresse ou lien modifiable en ligne, ticket 2961.

1. **À faire** : carte « N demande(s) d'autorisation à vérifier », en premier.
2. **Onglet « À autoriser »** dans la liste, pour les valideurs : demande envoyée (date, heure, auteur) et réponses des
   autres services. Ces offres ne sont plus dans « En préparation ».
3. **Boutons** : « Vérifier » (avant « Autoriser ou non »), « Publier » (avant « Vérifier et publier », aussi dans
   l'en-tête). « Offres sans autorisation » garde « Vérifier et publier ».
4. **Vue du valideur** : stories « Valideur », connecté en tant que Paul Martin (option `connecte` d'`AtsApp`,
   `compte` dans `store.ts`). Il ne crée ni ne modifie d'offre en dehors des demandes qui l'attendent.
5. **Brouillon** : le bloc au-dessus des onglets disparaît. À la place, un rappel avec les informations de l'offre
   (« Autorisation : 4 / 6 informations remplies ») et un onglet « Autorisation de recrutement » après « Annonce »
   (`OngletAutorisation.vue`) : ce qui est rempli ou non, qui autorise, et l'envoi. « Demander l'autorisation » est
   toujours dans l'en-tête. Le panneau du formulaire s'ouvre dès la création ; le bandeau nomme les champs manquants.
6. **Demande envoyée** : date et heure, par qui, réponse de chaque service (`SuiviDemande.vue`). Pendant l'attente, seuls
   les champs examinés par les valideurs sont verrouillés (Alice, 16/12/2026) : le socle, la famille (elle commande le
   métier), l'agent remplacé et le motif de départ. Ils portent la mention « Verrouillé » (`champsVerrouilles`,
   `aide.ts`). Le demandeur complète le reste : « Compléter » dans la liste, « Compléter l'annonce » dans l'en-tête.
   Le doc PO (section 4), qui bloque toute l'offre, est à mettre à jour sur ce point.
7. **Correction** : le valideur coche les champs et écrit un commentaire pour chacun. Le demandeur voit le champ précis
   et son commentaire partout (onglet, étapes, bloc, champ). « Enregistrer et renvoyer la demande » dans le bloc.
   **Autorisée à compléter** : story 7, « Compléter l'annonce » et liste de ce qui manque avant de publier.
8. **Historique d'activité** : seulement dans son onglet, retiré du menu « … ».

### Retours d'Alice sur ces écrans (16/12/2026)

- « À faire » : toutes les cartes sur une seule ligne, l'une sous l'autre seulement si la place manque.
- Fenêtre « Demander une correction », agrandie : une liste « Champ à corriger » par correction, puis son commentaire
  (remplace les cases à cocher du point 7). « Retirer », « Ajouter un champ à corriger », commentaire général en bas.
- « Facultatif » s'écrit sous le titre du champ, jamais dans le titre.
- Titre « Ce que les valideurs examinent » retiré de la liste (onglet et panneau).

Les sections ci-dessous décrivent les états précédents ; `BlocAutorisation.vue` n'existe plus.

## Les deux variantes : où le demandeur trouve le socle

Option `placement` d'`AtsApp` (`etapes.ts`, `choisirPlacement`).

1. **Sur place** (`sur_place`) : les champs du socle restent dans leur étape habituelle, avec la mention « Pour
   l'autorisation » à côté du libellé (`MarqueSocle.vue`). Une étape « Informations internes » (partie 2) porte le motif
   et les références du poste. Un encart « Demande d'autorisation » au-dessus des étapes (`SuiviSocle.vue`) compte les
   champs remplis, liste ceux qui manquent (un clic mène à leur étape) et porte le bouton « Demander l'autorisation ».
   D'abord placé sous les étapes, il tombait hors de l'écran : remonté au-dessus.
2. **Étape en tête** (`en_tete`) : une première partie « Demande d'autorisation », une étape « Le recrutement à
   autoriser », réunit les champs du socle de l'annonce, puis le motif et les références du poste. Ces champs ne sont
   plus dans leurs étapes habituelles (intitulé et métier quittent « Le poste », nombre de postes, statut, date de vacance
   et catégorie quittent « Le cadre du recrutement »). Au bas de cette étape, « Demander l'autorisation » à côté de
   « Enregistrer et continuer » dès que le socle est rempli.

Commun aux deux : « Demander l'autorisation » en haut à droite du formulaire (grisé tant que le socle n'est pas
rempli), et à la dernière étape à la place de « Publier l'offre » tant que l'offre n'est pas autorisée.

## Cycle de vie (doc PO, section 4)

- **Brouillon** → **En attente d'autorisation** (fenêtre de confirmation : le circuit, ce qui change pendant l'attente,
  ce qui manque encore à l'annonce) → **Autorisée** (« Prête à publier » quand l'annonce est complète) → **Publiée**.
- En attente : formulaire et page de l'offre en lecture seule pour le demandeur, qui peut « Retirer ma demande ».
- Valideur : bloc « Autorisation » en tête de la page de l'offre, « Autoriser », « Demander une correction », « Refuser »
  (commentaire obligatoire pour les deux derniers). Il peut modifier l'offre et remplit le code poste, le groupe RIFSEEP et
  le cycle de travail (lien « Les remplir »).
- **Correction demandée** : retour en brouillon, commentaire en tête du formulaire et de la page ; accords acquis gardés.
- **Refusée** : état final, lecture seule, « Dupliquer l'offre » pour relancer.
- Autorisée : modifier un champ du socle ouvre un avertissement (`GardeSocle.vue`) : « Garder l'autorisation » remet la
  valeur, « Modifier quand même » annule l'autorisation (retour en brouillon). Une fois publiée, la valeur est remise
  d'office (socle verrouillé).
- Liste « Mes offres » : statuts Brouillon, Correction demandée, En attente d'autorisation, Autorisée, Prête à publier,
  Refusée dans « En préparation » et dans le filtre Statut ; actions « Demander l'autorisation », « Autoriser ou non »,
  « Corriger ».

## Retour d'Alice (11/12/2026)

- **Variante 2 écartée** : les champs restent à leur place d'origine, avec la mention « Pour l'autorisation » de la
  variante 1. Stories retirées ; le code (`placement: 'en_tete'`) reste en place, inutilisé, à supprimer plus tard.
- **Encart « Demande d'autorisation » peu parlant**, ni par son contenu ni par sa place. À garder : être mené vers les
  champs manquants, depuis un endroit plus explicite et qui explique la demande. Remplacé par un panneau latéral (ci-dessous).
- **Panneau « Demande d'autorisation »** (`TiroirDemande.vue`, choix d'Alice) : il résume la demande et mène aux champs
  sans changer la navigation principale. On l'ouvre depuis le bouton « Demander l'autorisation » en haut à droite, toujours
  actif, et depuis le bandeau « Cette offre doit être autorisée avant d'être publiée » en tête du formulaire (pistes A et
  B retenues). Contenu : à quoi sert la demande, les 6 ou 7 informations examinées (valeur ou « À remplir », lien
  « Remplir » / « Modifier »), qui autorise, et « Envoyer la demande » en pied, actif quand tout est rempli. Il remplace
  l'encart sur les étapes et la fenêtre de confirmation. Il ne se ferme qu'avec sa croix : on remplit le formulaire en le
  gardant ouvert. « Remplir » ouvre l'étape, centre le champ, le surligne un instant et y place le curseur. Depuis la
  page de l'offre, « Remplir » ouvre le formulaire à la bonne étape.

## Retours d'Alice sur le panneau (11/12/2026)

- « Remplir » / « Modifier » ferme le panneau, pour remplir le champ en pleine largeur ; le curseur va dans le champ.
- La mention « Pour l'autorisation » reste à droite du libellé, sur la même ligne.
- Plus de partie « Informations internes » : le motif de recrutement et les références du poste sont à la fin de l'étape
  « Le cadre du recrutement », sous un intertitre « Informations internes · jamais publiées ». Même chose dans le résumé
  du cadre sur la page de l'offre ; l'onglet « Informations internes » disparaît.
- Suite (Alice, 11/12/2026), selon les règles d'harmonisation des champs du 10/12 (cadre commun, aide grise sous le
  libellé, largeur selon la réponse) : le motif de recrutement est à côté du statut du poste ; dessous, la date de vacance,
  puis agent remplacé et motif de départ sur une même ligne. Chacun porte « Non visible des candidats » en gris. Plus
  d'intertitres « Informations internes » ni « Motif du recrutement ». « Références du poste » garde son intertitre, avec
  « Remplies par les valideurs pendant l'autorisation. Non visibles des candidats. » ; ce sont de vrais champs (code poste
  au tiers, groupe RIFSEEP et cycle à la moitié), grisés avec « Rempli par les valideurs » tant que ce n'est pas au
  valideur de les remplir.
- Question d'Alice : faut-il garder à la fois le statut du poste et le motif de recrutement ? Ils se recoupent
  (« Création de poste » dans les deux ; « Poste vacant » ≈ « Vacance de poste »). À trancher.

## Correction : champs en erreur (Alice, 11/12/2026)

- Le champ visé par une correction est en erreur dans le formulaire (cadre rouge, « À corriger, à la demande de Paul
  Martin (Bureau budget). »), jusqu'à ce que sa valeur change. Dans le panneau, il porte « À corriger » et le lien
  « Corriger ». Démo : 0153, nombre de postes.
- Pour savoir quels champs viser, la fenêtre « Demander une correction » du valideur propose, en plus du commentaire, la
  liste des champs du socle à cocher (facultatif). Ajout du proto, à valider.
- Tant qu'un champ à corriger n'a pas changé, il compte comme non rempli : « Envoyer la demande » est grisé (« À corriger
  avant d'envoyer la demande : nombre de postes. ») et l'étape affiche « 1 champ à corriger » en rouge dans la liste des
  étapes (Alice, 11/12/2026).

## Données de démo

Circuit : Bureau recrutement (Camille Moreau, Anne Dubois) et Bureau budget (Paul Martin), en parallèle. Camille Moreau,
le compte connecté, est valideuse du Bureau recrutement. Offres : 0151 socle incomplet, 0145 socle rempli, 0148 en
attente (demandée par Camille), 0160 en attente (demandée par Julien, Camille valide), 0153 correction demandée par le
budget, 0158 autorisée et complète, 0159 autorisée mais à compléter, 0140 refusée. Les offres déjà publiées sont marquées autorisées.
Clé de session `csplab-proto-offre-autorisation-v11` : à monter à chaque changement des données de démo.

## Hypothèses du proto (à confirmer)

- On ne répond pas à sa propre demande, même en étant valideur (`estValideur`).
- Le valideur répond depuis la page de l'offre ; le formulaire en étapes lui rappelle seulement qu'il est valideur.
- Agent remplacé et motif de départ ne s'affichent que pour un remplacement ou un renouvellement.
- Groupes RIFSEEP proposés : Groupe 1 à 4 (liste fictive).

## Pas encore fait

- Forcer l'autorisation (superviseur), paramétrage du circuit dans les Paramètres, notifications.
- Questions « à trancher » du doc PO : commentaire du demandeur au moment de la demande, plusieurs valideurs qui modifient
  en même temps, accords acquis quand le socle change pendant une correction.
- Positionnement dans la hiérarchie (demandé par les SPM) : non ajouté, à discuter.
