# The CSPLab Ingestion

This is the Ingestion service for CSPLab.

## How-to

### Build it

```sh
mise ingestion:build
```

### Running it

```sh
mise ingestion:dev
```

The service listen on http://127.0.0.1:8002

## Talentsoft

- Registering and removing webhooks (`mise run ingestion:talentsoft:webhooks`): [docs/guides/talentsoft_webhooks.md](../../docs/guides/talentsoft_webhooks.md)
- How Talentsoft offers map to API v1 fields: annex « Correspondance entre le format Talentsoft et l'API v1 » of [guide_api.md](../web/presentation/static/api/guide_api.md)

## License

This work is released under the MIT License (see LICENSE).
