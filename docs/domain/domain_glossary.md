# Glossaire métier

Ce glossaire définit les termes du métier qu'on garde en français dans les identifiants. Les règles pour ajouter un terme et pour l'écrire sont dans [Nommage des identifiants](../conventions/identifier_naming.md).

- `candidature` : dossier qu'un candidat dépose sur une offre. On n'écrit pas `application`, qui désigne aussi la couche `application/`.
- `candidat` : personne qui dépose une candidature.
- `offre` : annonce d'emploi publiée sur Choisir le service public.
- `recrutement` : processus d'un organisme pour une offre, avec ses étapes, ses candidatures et son équipe.
- `etape` : étape d'un recrutement où se trouve une candidature.
- `organisme` : employeur public qui recrute.
- `agent` : personne d'un organisme qui utilise l'ATS. C'est un utilisateur qui a un profil d'agent ; il peut aussi avoir un profil de candidat.
- `superviseur`, `agent` : rôles d'un agent dans un organisme. Un agent qui a le rôle `superviseur` voit tous les recrutements de l'organisme et gère les agents de l'organisme. Un agent qui a le rôle `agent` voit les recrutements où il a un rôle.
- `responsable`, `recruteur`, `contributeur` : rôles d'un agent dans un recrutement. `recruteur` est aussi le nom du contexte du back qui couvre le recrutement du côté des organismes : recrutements, étapes, candidatures reçues.
- `publicateur`, `redacteur`, `lecteur` : rôles d'un agent sur les offres de son organisme. Un `publicateur` les rédige et les publie, un `redacteur` les rédige, un `lecteur` les consulte.
- `versant` : fonction publique d'État, territoriale ou hospitalière.
- `categorie` : catégorie statutaire A, B ou C.
- `corps`, `grade`, `concours`, `metier`, `domaineFonctionnel`, `referentiel` : notions statutaires et nomenclatures de la fonction publique.
- `emploiReference` : emploi de référence du répertoire des métiers de la fonction publique (RMFP), qui regroupe les métiers d'un même code CSP. L'API publique le nomme `emploi_csp` (`code_emploi_csp`, `libelle_emploi_csp`).
- `siret` : identifiant d'un établissement au répertoire SIRENE.
