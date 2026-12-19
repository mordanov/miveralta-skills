# Backup and restore

Rule: D-23 (`<platform>/standards/database.md`). Container and user names come from `<platform>/config/infrastructure.yaml`; never write passwords into commands or files.

## Backup one database
```
docker exec <postgres-container> pg_dump -U <app>_user -Fc <app> > <app>_$(date +%Y%m%d_%H%M%S).dump
```
Store dumps outside the repository and outside the container. Dumps contain data: protect with mode 0600.

## Restore into an empty database
```
docker exec -i <postgres-container> pg_restore -U <app>_user -d <app>_restore_check --no-owner < <file>.dump
```
Restore first into a scratch database (`<app>_restore_check`), verify row counts, then drop the scratch database. Restoring over production needs explicit user approval.

## Test the restore (required once)
1. Backup. 2. Restore to scratch. 3. Run `alembic current` and a read query. 4. Record the date in `docs/deployment-administration-guide.md`.

## Open item
No scheduled backup job exists in the shared infra (decision D-23). State this gap in the deployment guide.
