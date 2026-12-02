# Prototype « Refus de candidature »

Session du 02/12/2026 (Alice), pour la rencontre des organismes testeurs du 07/12/2026.

## Point de départ

- Retours des tests (5 organismes sur 7) : on ne sait pas ce qui part au candidat au refus ; le motif semble envoyé ;
  le MEF veut voir le courriel avant l'envoi ; Culture veut qu'on lui ouvre la messagerie et des modèles par statut.
- Application aujourd'hui : fenêtre « Refus de candidature » (motif obligatoire), dont le texte dit que « le candidat
  sera informé du changement de statut » sans dire comment.
- Direction MVP : modèles de message par organisme, choisis et adaptés par le recruteur, aperçu avant envoi, rien
  d'automatique.

## Variantes

- **B. Tiroir côte à côte** : motif (badge « Interne ») et message (modèle modifiable) à gauche, aperçu de ce que reçoit
  le candidat à droite. « Refuser et envoyer » ou « Refuser sans envoyer de message ».
- **C. Refuser, puis écrire** : la fenêtre de refus garde le motif et annonce qu'aucun message ne part ; la messagerie
  s'ouvre ensuite avec le modèle rempli. « Plus tard » laisse un signal « Candidat pas encore prévenu » sur la carte.
- La variante A (fenêtre en deux temps) a été écartée par Alice.

## Hypothèses

- Motifs : ceux de l'application, plus trois motifs « fonction publique » à aligner avec la liste du MEF.
- Trois modèles fictifs (après étude du dossier, après entretien, poste pourvu) ; le modèle proposé dépend de la colonne
  d'origine.
- Refus groupé : un message par candidat, chacun dans sa conversation, avec son nom.

## Design system

- Rien de modifié dans les composants partagés. Kanban simplifié propre au prototype (`shared/RecrutementKanban.vue`).
- Manque : un champ « aperçu de message » (rendu tel que le candidat le reçoit), réutilisable pour la messagerie.
