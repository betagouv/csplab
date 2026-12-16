# Ingestion

Service qui reçoit les webhooks Talentsoft, récupère les offres et les référentiels, et les transmet au web, avec FastAPI et Celery. `mise run ingestion:dev` le lance sur http://127.0.0.1:8002.

- [Suivi des tâches avec Flower](../../docs/guides/flower.md)
- [Webhooks Talentsoft](../../docs/guides/talentsoft_webhooks.md)
- Correspondance entre les offres Talentsoft et l'API v1 : annexe du [guide de l'API](../web/presentation/static/api/guide_api.md)

## Licence

Ce service est publié sous licence MIT (voir [LICENSE](../../LICENSE)).
