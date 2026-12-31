# ProConnect

The part of the ProConnect login shared by the services of the CSPLab monorepo.

**No Django — only `authlib` and `joserfc`.** A Django upgrade never requires a new version of this package ([ADR-019](../../docs/architecture-decisions/ADR-019-independent-editorial-tool.md)).

## Contents

`client.py`:

- the ProConnect endpoints
- `fetch_userinfo_claims` — fetch and decode the userinfo response
- `build_logout_url` — build the URL that ends the ProConnect session

Each service keeps its own client registration, account lookup, login log and views.

## Dependency rules

| Allowed | Forbidden |
|---------|-----------|
| `authlib` (except `authlib.integrations.django_client`), `joserfc`, stdlib | Django, DRF, ORM, `web`, `cms` |
