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

### Flower

Locally, `mise ingestion:dev` also starts Flower on `FLOWER_PORT`.

Flower is not exposed by the deployed service. To monitor the demo or prod Celery tasks, run it on your machine, connected to the environment's Redis broker through a Scalingo SSH tunnel:

```sh
mise run ingestion:flower:remote -- demo   # or prod
```

Prerequisites: `mise x scalingo-cli@1 -- scalingo login` done, an SSH key registered on Scalingo, and access to the `csplab-ingestion(-demo)` app. Flower listens on http://127.0.0.1:5556 only (`FLOWER_REMOTE_PORT` to change it), next to the local Flower; the tunnel closes when Flower stops (Ctrl+C). Flower can revoke tasks and shut down workers: on prod, use it to observe.

## Talentsoft

- Registering and removing webhooks (`mise run ingestion:talentsoft:webhooks`): [docs/guides/talentsoft_webhooks.md](../../docs/guides/talentsoft_webhooks.md)
- How Talentsoft offers map to API v1 fields: annex « Correspondance entre le format Talentsoft et l'API v1 » of [guide_api.md](../web/presentation/static/api/guide_api.md)

## License

This work is released under the MIT License (see LICENSE).
