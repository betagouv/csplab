# Proto « Gabarit courriels »

Statut : À arbitrer
Périmètre actif : gabarit compact des cinq courriels de l'ATS.
Passe en cours : aucune.
Décisions actées : variante B compacte (bloc-marque sur une ligne, sans devise), écriture neutre.
Options ouvertes : validation du bloc-marque, titres du bandeau et textes d'aperçu.

Ticket [2382](https://github.com/betagouv/csplab/issues/2382), avec les textes des tickets 2383 à 2387.

## Variante retenue

**B. Compacte** : bloc-marque sur une ligne, sans la devise, CSPLab à droite. La variante A (bloc-marque empilé avec
la devise) a été écartée.

## Mode design

Interrupteur demandé pour donner du corps au courriel. Pas d'identité graphique encore :
proposition libre, sur le thème du recrutement.

- Liseré bleu, corail et menthe au-dessus de l'en-tête.
- Bandeau lavande : étiquette (Invitation, Candidature, Message), titre et illustration propre à chaque courriel
  (bâtiment, équipe, candidature validée, enveloppe, bulles de dialogue).
- Coins arrondis sur la carte, le bandeau et le bouton ; pied teinté en gris.
- Sans images, le bandeau garde son étiquette et son titre. Sur téléphone, l'illustration passe à 80 px.
- Le bouton reste visible sans défiler sur 375 × 667 px (bas du bouton à 490 px au pire). HTML d'environ 9 Ko.

À trancher :

- les cinq titres du bandeau sont des propositions, absents des tickets. Le titre s'ajoute à la version texte ;
- les illustrations sont en SVG dans le prototype. En production, il faudra des PNG hébergés, car Gmail et Outlook
  n'affichent pas le SVG ;
- Outlook sur ordinateur n'affiche pas les coins arrondis : les angles y seront droits.

## Écriture neutre

Aucune formulation genrée dans les courriels : « Vous avez reçu une invitation » au lieu de « Vous êtes invité »,
« dont vous ferez partie » au lieu de « auxquels vous serez rattaché », titres du bandeau sans « un recruteur » ni
« un candidat » (« Vous avez reçu un message », « Vous avez reçu une réponse »).

## Écarts avec les tickets 2383 à 2387

Le 2382 l'emporte :

- objet sans le préfixe « CSPLab | » ;
- « Bonjour [Prénom Nom], » ;
- signature candidat « L'équipe [organisme] » ;
- mention de non-réponse dans le pied seulement.

## Invitation à un organisme : texte revu

- « Vous avez reçu une invitation à rejoindre l'organisme **[organisme]** sur l'ATS CSPLab. » Le nom de l'organisme est en gras.
- Puis une phrase de droits selon le rôle. Le ticket 2383 parle de « Responsable organisme ou Agent », or l'application
  ne connaît que Superviseur et Agent :
  - Superviseur : administrer l'organisme, inviter des utilisateurs, attribuer les responsables des recrutements et
    gérer toutes les offres d'emploi ;
  - Agent : accéder à l'espace de l'organisme et participer aux recrutements dont il fera partie, avec en option
    « rédiger » ou « rédiger et publier » les offres d'emploi (droits du prototype offre-sans-autorisation).
- Objet : « Rejoignez l'organisme [organisme] sur ATS CSPLab ».
- Le sélecteur « Rôle » de l'aperçu montre les quatre cas. « Rôle de » devient « rôle d' » devant Agent.

## Accusé de réception : texte revu

- « Votre candidature à l'offre **[offre]** pour l'employeur [organisme] a bien été reçue le [date]. » L'intitulé de
  l'offre est en gras.
- « pour l'employeur » plutôt que « au » : un mot fixe comme « au » ne s'accorde pas avec tous les noms d'organisme, et
  « employeur » parle mieux aux candidats qu'« organisme ».
- Objet : « Candidature reçue : [offre] », sans l'organisme, déjà affiché dans l'expéditeur (« [organisme] via CSPLab »).

## Réponse du candidat : texte revu

- « [candidat] a répondu à votre message concernant sa candidature à l'offre **[offre]**. » L'intitulé de l'offre est
  en gras.

## Nouveau message : texte revu

- « Vous avez reçu un nouveau message concernant votre candidature à l'offre **[offre]** pour l'employeur [organisme]. »
  L'intitulé de l'offre est en gras.

## Invitation au recrutement : texte revu

- « Vous avez reçu une invitation à rejoindre l'équipe de recrutement pour l'offre **[offre]** au sein de l'organisme [organisme]. »
  L'intitulé de l'offre est en gras.
- « Vous aurez le rôle de [rôle] : » suivi des droits du rôle, repris de la description affichée dans l'application
  (`features/equipe-recrutement/constants/equipe-recrutement.ts`). Il faut donc un texte par rôle.
- Bouton : « Accéder au recrutement ».
- Objet : « Suivez le recrutement [offre] sur ATS CSPLab ».

## À trancher

- **Marianne** : le fichier officiel n'est pas dans le dépôt, un rectangle gris tient sa place.
- **Bloc-marque** : « République Française » et la devise sont en vrai texte, car le 2382 exclut le texte dans les images. À valider au regard de la charte de l'État, comme l'absence de devise et le rendu en mode sombre.
- **Textes d'aperçu** : seul celui du nouveau message vient du ticket, les quatre autres sont des propositions.
- **Réponse du candidat** : une seule phrase dans le ticket 2387, le 2382 en demande 2 à 3.

## Vérifié dans Storybook

- Bouton de 48 px de haut, entièrement visible sur un écran de 375 × 667 px pour les cinq courriels.
- Contrastes des textes, liens et boutons : 4,74 au minimum (AA), en clair et en sombre.
- Images désactivées, nom manquant, version texte. HTML d'environ 6 Ko.

## Reste à faire

- Recette du ticket avec de vrais envois : Outlook, Gmail, Apple Mail, messagerie d'un organisme pilote, NVDA ou VoiceOver. Le mode sombre de l'aperçu ne reproduit pas les couleurs que certaines messageries imposent.
- Fichiers HTML et texte à remettre à Lucas.

## Système de design

Aucun composant partagé modifié.
