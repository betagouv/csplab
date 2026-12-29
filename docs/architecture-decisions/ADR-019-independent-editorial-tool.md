---
status: accepté
date: 2026-12-29
decision-makers:
  - Amaury Leproux
  - Antoine Augusti
  - Lucas Poulain
  - Vincent Porte
---

# ADR-019 : Publier les contenus éditoriaux avec un outil indépendant du site

## Contexte et problème

Comment publier les contenus éditoriaux pour que le site reste disponible quand l'outil de rédaction est en panne ?

Des agents publient les actualités du site grand public sans passer par un développeur. L'outil qu'ils utilisent s'arrête aussi pendant ses mises à jour.

## Décision

Le site affiche les contenus éditoriaux sans jamais appeler l'outil de rédaction. Les deux échangent par un stockage privé :

- L'outil est un service Wagtail à part, `src/cms`, avec sa propre base de données. Le code du site reste dans `src/web`.
- À chaque publication, l'outil écrit dans le stockage les textes en JSON, les images, et en dernier le manifeste, qui liste les contenus en ligne. Le site ne voit donc jamais une publication à moitié écrite. Pour un retrait, l'outil met à jour le manifeste avant d'effacer le contenu.
- Le site lit les textes toutes les 5 minutes et en garde une copie. Si une lecture échoue, il continue avec la dernière copie, sans limite de durée.
- Le site ne copie pas les images : il va les chercher dans le stockage et les sert lui-même, sans exposer le stockage au public.
- L'outil a le droit d'écrire dans le stockage, le site a seulement le droit de lire.

Il y a trois façons de retirer un contenu :

- Le retrait ordinaire se fait dans l'outil, et une nouvelle publication remet le contenu en ligne.
- Le retrait programmé se fait à la date choisie dans l'outil. Passé cette date, le site n'affiche plus le contenu, même si l'outil ou le stockage est en panne.
- Le retrait d'urgence se fait par une commande côté site, même si l'outil est en panne. Le contenu reste retiré aux lectures suivantes, même s'il est publié à nouveau dans l'outil. Seul un geste volontaire côté site le remet en ligne.

Wagtail publie avec son propre code : `src/cms` utilise donc ses signaux pour lancer l'envoi vers le stockage, une fois la publication enregistrée en base. Un passage programmé rattrape les envois qui ont échoué. L'[ADR-009](ADR-009-idiomatic-django-switch.md) reste vraie : dans `src/web`, la traçabilité passe par un appel explicite, sans signal.

## Options considérées

1. Wagtail dans `src/web`, comme dans le [prototype](https://github.com/betagouv/csplab/pull/2469) : l'équipe garde un seul service, mais une panne ou une mise à jour de l'outil toucherait le site.
2. Sites Conformes (anciennement Sites Faciles), un outil de l'État pour créer des sites, lui aussi fondé sur Wagtail : il couvre un site entier, alors que nous avons besoin d'un outil limité à nos contenus, avec un écran de rédaction adapté à nos utilisateurs.
3. Un service séparé, que le site interroge directement : il n'y a pas de stockage à gérer, mais le site dépendrait de l'outil pour s'afficher.
4. Un service séparé, qui échange avec le site par un stockage. C'est l'option retenue.

## Conséquences

- Quand l'outil est en panne, le site affiche tout ce qui est déjà publié. Quand le stockage est en panne, il affiche les textes sans leurs images, et sans image cassée.
- On met à jour l'outil sans livrer le site.
- En fonctionnement normal, un contenu publié apparaît sur le site en moins de 10 minutes, et au plus tard 20 minutes après l'heure prévue pour une publication programmée. Un retrait ordinaire suit les mêmes délais.
- Quand l'envoi d'un contenu vers le stockage échoue, l'outil l'indique comme publié alors que le site n'a pas changé : l'équipe surveille ces échecs.
- L'équipe a un service de plus à déployer, à superviser, à sauvegarder et à homologuer avant sa mise en production.
- L'équipe garde les gabarits d'aperçu de l'outil proches de ceux du site, pour que l'aperçu reste fidèle.
- Le retrait d'urgence demande une personne qui peut lancer une commande sur le site.
- Le site et l'outil partagent, dans la bibliothèque `libs/proconnect`, la partie de la connexion par ProConnect qui ne dépend pas de Django. Le reste est écrit dans chaque service : une mise à jour de Django ne demande donc pas de nouvelle version de la bibliothèque.

## Confirmation

- Dans la CI, en erreur, des tests du site vérifieront que les textes s'affichent quand le stockage ne répond pas, et qu'un contenu retiré en urgence ne revient pas à la lecture suivante.
- À la main, on vérifiera sur la démo que le site ne peut pas écrire dans le stockage.
- Le relecteur d'une PR vérifie à la main que `src/web` et `src/cms` ne dépendent pas l'un de l'autre.
