# Webhooks Talentsoft

Par un [webhook](https://developers.cegid.com/docreference/BusinessUnits/Recruiting-developer-portal/webhooks/_index.html), Talentsoft prévient l'ingestion quand une offre est créée, modifiée, supprimée ou change de statut. Par défaut, il envoie ces changements toutes les 15 minutes.

## Avant de créer un webhook

Les identifiants « back » de l'instance Talentsoft sont à déclarer dans les deux services :

1. Dans l'administration Django du web, une `Source` de type `TALENTSOFT`, avec le client ID dans `client_id_back`.
2. Dans le [secret](env_variables.md) `TALENTSOFT_CREDENTIALS` de l'ingestion, une entrée avec `client_id`, `client_secret`, `base_url` et `"role": "back"`.

L'ingestion lit ces déclarations à son démarrage : la redémarrer après un changement.

## Créer ou supprimer un webhook

La [tâche mise](mise.md) `mise run ingestion:talentsoft:webhooks` pose les questions une par une : action, instance, adresse à appeler et événements, ou `hookId` à supprimer. Elle propose les instances du secret `TALENTSOFT_CREDENTIALS` chargé en local, ou la saisie d'autres identifiants. Elle contacte Talentsoft après une confirmation finale.

Elle affiche ensuite un résumé, à copier dans Vaultwarden : ses `hookId` sont nécessaires pour supprimer les webhooks. Après une suppression, la note est à mettre à jour.

## En cas de blocage

- Création ou suppression interrompue par un refus de Talentsoft, une coupure réseau ou un Ctrl+C : les opérations déjà faites sont conservées, et leurs `hookId` sont dans le résumé. Après une coupure ou un Ctrl+C, l'opération en cours a pu aboutir sans que son `hookId` soit affiché.
- Webhook refusé avec « Invalid client_id » (403) : la `Source` manque dans le web, ou l'ingestion est à redémarrer.
- Webhook refusé avec « TalentSoft credentials not configured » (500) : l'entrée manque dans `TALENTSOFT_CREDENTIALS`, ou l'ingestion est à redémarrer.

La [documentation de l'API](https://developers.cegid.com/api-details#api=cegid-talentsoft-recruiting-customer&product=cegid-talentsoft#webhooks) décrit les appels que fait la tâche.
