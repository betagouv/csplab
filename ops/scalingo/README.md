# Scalingo monitoring

Export of the notifiers and metric alerts configured on the Scalingo apps (region `osc-fr1`). Scalingo stays the source of truth: change the configuration there, then update these files in the same PR.

- `notifiers.json`: notifiers per app.
  - `n8n` sends `app_deployed` to the n8n workflow « CSPLab · Déploiements · Annonces Scalingo → Tchap », which announces deployments.
  - `n8n alertes` sends to the n8n workflow « CSPLab · Supervision · Alertes Scalingo → Tchap », which posts in the monitoring Tchap room:
    - crashes, unexpected restarts, stops, suspended addons and failed database backups or maintenances;
    - environment variable changes (variable names and author, never the values);
    - collaborator invitations, acceptances, removals and role changes;
    - one-off containers (`scalingo run`), with the command and the user who started it.

    Scalingo has no notifier event for `db-tunnel`. The last segment of its webhook path is a random token, replaced here by `<token>`: read it in the workflow's Webhook node.
  - The default email notifier writes to the app collaborators.
- `alerts.json`: metric alerts per app. Each alert fires when the metric stays at or above `limit` for `duration_before_trigger`, is sent again every `remind_every` while active, and goes to the `n8n alertes` notifier. `memory` is a ratio of the container memory (`0.9` is 90 %).

Read the current configuration with the CLI:

```bash
scalingo --region osc-fr1 --app <app> notifiers
scalingo --region osc-fr1 --app <app> notifiers-details <notifier-id>
scalingo --region osc-fr1 --app <app> alerts
```
