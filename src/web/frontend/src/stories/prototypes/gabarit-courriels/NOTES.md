# Proto « Gabarit courriels »

Ticket [2382](https://github.com/betagouv/csplab/issues/2382), avec les textes des tickets 2383 à 2387.

## Variantes

Seul l'en-tête change.

- **A. Institutionnelle** : bloc-marque empilé avec la devise, CSPLab à côté.
- **B. Compacte** : une ligne, sans la devise. Le bouton remonte de 75 px sur téléphone.

## Écarts avec les tickets 2383 à 2387

Le 2382 l'emporte :

- objet sans le préfixe « CSPLab | » ;
- « Bonjour [Prénom Nom], » ;
- signature candidat « L'équipe [organisme] » ;
- mention de non-réponse dans le pied seulement.

## À trancher

- **Marianne** : le fichier officiel n'est pas dans le dépôt, un rectangle gris tient sa place.
- **Bloc-marque** : « République Française » et la devise sont en vrai texte, car le 2382 exclut le texte dans les images. À valider au regard de la charte de l'État, comme l'absence de devise en B et le rendu en mode sombre.
- **Objet de l'invitation à un recrutement** : l'intitulé arrive après les 40 premiers caractères.
- **Textes d'aperçu** : seul celui du nouveau message vient du ticket, les quatre autres sont des propositions.
- **Réponse du candidat** : une seule phrase dans le ticket 2387, le 2382 en demande 2 à 3.

## Vérifié dans Storybook

- Bouton de 48 px de haut, entièrement visible sur un écran de 375 × 667 px pour les cinq courriels.
- Contrastes des textes, liens et boutons : 4,74 au minimum (AA), en clair et en sombre.
- Images désactivées, nom manquant, version texte. HTML d'environ 6 Ko.

## Reste à faire

- Recette du ticket avec de vrais envois : Outlook, Gmail, Apple Mail, messagerie d'un organisme pilote, NVDA ou VoiceOver. Le mode sombre de l'aperçu ne reproduit pas les couleurs que certaines messageries imposent.
- Fichiers HTML et texte à remettre à Lucas, une fois la variante choisie.

## Système de design

Aucun composant partagé modifié.
