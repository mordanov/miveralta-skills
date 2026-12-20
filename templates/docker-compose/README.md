# Docker Compose reference fragments

These files are references. `scripts/scaffold.sh` does not copy them. Copy and adapt the parts you need.

| File | Use |
|---|---|
| `standalone.compose.yaml` | Standalone mode: app, PostgreSQL 18, one-shot migrate service, named volume, hardening (D-26, D-27). |
| `shared-vps.compose.snippet.yaml` | App and migrate services for the shared `web-folders` infra repository. Uses `<APP>_IMAGE_TAG` and no secret defaults. |
| `worker.compose.snippet.yaml` | Worker or bot service with no ports and no domain. |
| `dev.override.yaml` | Development override that publishes ports on localhost only. |

## Rules in every fragment

- No `version:` key.
- Secrets use `${VAR:?message}`. No `change-me` defaults.
- `restart: unless-stopped`, named volumes, log rotation, healthchecks without `curl`.
- `depends_on` uses `service_healthy` for the database and `service_completed_successfully` for migrations.
- `expose` for services behind nginx. Database ports are never published in production.
- Hardening: `read_only` with `tmpfs`, `cap_drop: [ALL]`, `no-new-privileges`, `mem_limit`. Remove `read_only` when the app must write to its root file system.

## PostgreSQL provisioning notes

- Standalone mode: the `postgres` image creates the database and role from `POSTGRES_DB`, `POSTGRES_USER` and `POSTGRES_PASSWORD` on first start only.
- Shared mode: the infra repository creates one role and one database per app (`db-password-sync` reads the `db:` block of `sites.yaml`; app services depend on it with `service_completed_successfully`). The role is not a superuser and has no CREATEDB (D-20). Do not create roles from the app.
- Keep the PostgreSQL major version equal to production in local compose and CI (D-21).
- PostgreSQL 18 images store data under `/var/lib/postgresql`. Mount the parent directory, as the infra repository does.

## Warnings

- Never run `docker compose down -v`, `docker volume prune` or `docker system prune --volumes` (D-28).
- Do not mount `/var/run/docker.sock` into an application container (D-49).
