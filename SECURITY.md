# Politique de sécurité

## Signaler une vulnérabilité

Merci de ne pas ouvrir d'issue, de discussion ou de PR publique pour une faille de sécurité. Deux canaux privés sont disponibles, en français ou en anglais :

- le [signalement privé sur GitHub](https://github.com/betagouv/csplab/security/advisories/new)
- l'adresse [ops.csplab@beta.gouv.fr](mailto:ops.csplab@beta.gouv.fr), également publiée dans le [`security.txt`](https://csplab.beta.gouv.fr/.well-known/security.txt) du service

Indiquez si possible :

- le service, l'URL ou le commit concerné
- les étapes pour reproduire le problème
- l'impact constaté ou supposé

N'envoyez pas de données personnelles réelles : une description ou un extrait masqué suffit.

## Règles à respecter

- N'exploitez pas la faille au-delà de ce qui est nécessaire pour la démontrer.
- Ne consultez, modifiez ou supprimez pas les données d'autrui. Si vous y accédez par accident, arrêtez-vous et signalez-le.
- Ne dégradez pas le service : pas de déni de service, d'envoi en masse, d'hameçonnage ni d'ingénierie sociale.
- Laissez-nous le temps de corriger la faille avant d'en publier les détails.

Les signalements ne donnent pas lieu à une récompense actuellement.

Vous pouvez aussi passer par le [formulaire de la DINUM](https://vdp.numerique.gouv.fr/p/Send-a-report). Sa [politique de divulgation](https://vdp.numerique.gouv.fr/p/Policy) s'applique alors, et elle est plus stricte : elle demande notamment de ne rien divulguer à des tiers.

## Périmètre

Cette politique couvre le code de ce dépôt et les services CSPLab déployés à partir de celui-ci. Les correctifs sont apportés à la branche `main` : les versions antérieures ne sont pas maintenues.

Une faille dans une dépendance se signale à ses mainteneurs. Prévenez-nous aussi si elle est exploitable dans CSPLab.

## Pratiques de l'équipe

CSPLab suit les [standards de sécurité de beta.gouv.fr](https://github.com/betagouv/standards/tree/main/s%C3%A9curit%C3%A9), qui portent sur l'homologation, la sensibilisation de l'équipe et l'analyse des risques.

Sur ce dépôt, GitHub analyse le code avec CodeQL, signale les dépendances vulnérables avec Dependabot et détecte les secrets, dont il bloque l'envoi. Le [dossier d'architecture technique](docs/dat/dossier-architecture-technique.md#45-maintien-en-condition-de-sécurité) détaille le maintien en condition de sécurité et la gestion des vulnérabilités.
