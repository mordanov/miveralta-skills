# Database standard

## 1. Purpose

Keep schema change safe, keep apps isolated on a shared PostgreSQL cluster, and make data recoverable.

## 2. Scope

Applies to every app that uses PostgreSQL, including bots. PostgreSQL itself is optional (D-16). Container and compose rules are in `standards/docker.md`. Provisioning on the VPS is in `standards/infrastructure.md`. Test rules are in `standards/testing.md`.

## 3. Mandatory requirements

- `DB-M01 [D-17]` An app that uses PostgreSQL MUST use SQLAlchemy 2.x async (`Mapped[]` typed models), asyncpg and Alembic. Bots with a database follow the same rule.
- `DB-M02 [D-17]` Production code MUST NOT call `create_all`, run startup DDL, or run `ALTER TABLE ... IF NOT EXISTS` or `CREATE TABLE IF NOT EXISTS` at startup. Schema change MUST go through Alembic.
- `DB-M03 [D-18]` Migration files MUST be named `NNNN_short_description.py` (sequential, zero padded). Each migration MUST make one schema change.
- `DB-M04 [D-18]` Data seeding MUST be explicit and idempotent.
- `DB-M05 [D-19]` Migrations MUST NOT run inside the application `CMD`. Run them as a one-shot `<app>-migrate` service gated by `service_completed_successfully`, or use an advisory lock in the entrypoint when only one container exists.
- `DB-M06 [D-20]` Each app MUST have its own database `<app>` (snake case) and role `<app>_user` on a shared cluster. Variables: `<APP>_POSTGRES_DB`, `<APP>_POSTGRES_USER`, `<APP>_POSTGRES_PASSWORD`.
- `DB-M07 [D-20]` The app role MUST NOT be a superuser and MUST NOT have CREATEDB. The infra repo creates the database and role, idempotently.
- `DB-M08 [D-22]` `GET /health/ready` MUST check the database. See `ARCH-M03`.
- `DB-M09 [D-23]` An app that holds data MUST have a documented backup and restore procedure (`pg_dump -Fc` and `pg_restore`) in `docs/deployment-administration-guide.md`.
- `DB-M10 [D-23]` The restore MUST be tested at least once, and the date recorded in the administration guide.
- `DB-M11 [D-26]` Production compose MUST NOT publish the database port. See `DOCKER-M10`.

## 4. Recommended practices

- `DB-R01 [D-21]` Local compose and CI SHOULD use the same PostgreSQL major version as production (currently 18.x in web-folders), with a pinned image tag.
- `DB-R02 [D-23]` A scheduled backup job SHOULD exist. The platform flags the missing schedule in web-folders as an open item.
- `DB-R03 [D-14]` CI SHOULD run `alembic upgrade head`, `alembic check` and a heads check. See `TEST-R04`.
- `DB-R04 [D-18]` A migration SHOULD be reviewed for lock time before it runs on a large table. Assumption: no repo gives data volume figures.

## 5. Optional practices

- `DB-O01 [D-16]` An app without persistent relational data MAY have no database. Do not add one.
- `DB-O02 [D-17]` An existing app MAY keep psycopg3 sync (solfeo-exercises style) until it is rewritten.
- `DB-O03 [D-16]` A small app MAY use SQLite or JSON state when it has no PostgreSQL requirement (fitstars, verdecora-bot, asmt_ase1_pdp). Then `TEST-M04` does not apply.

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| Startup DDL | news-site | Alembic migration. |
| `create_all` | poetry-site | Alembic. |
| `CREATE TABLE IF NOT EXISTS` at startup | flight-search-bot, file-uploader-bot, fuel-weather-bot | Alembic migration. |
| `alembic upgrade head && uvicorn` in `CMD` | family-kitchen-recipes, label-system, movie-catalog, ideal-city-finder, google-timeline | One-shot migrate service (`DB-M05`). movie-catalog's own audit rates this P1. |
| Random hash migration names | ideal-city-finder | `NNNN_` names. |
| Date-prefixed names | reminders2-app, family-assistant (mid-stream) | `NNNN_` names. |
| Published database port | label-system, ideal-city-finder | Internal network only. |
| pgweb published on 5433 | portuguese-expenses | Remove it from production. |
| No scheduled backup | web-folders | `DB-R02`. |

## 7. Implementation examples

Typed model:

```python
from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Note(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
```

Migration naming:

```text
alembic/versions/0001_create_notes.py
alembic/versions/0002_add_notes_owner.py
```

One-shot migrate service (compose rules: `standards/docker.md`):

```yaml
services:
  app-migrate:
    image: ghcr.io/example/app:${APP_IMAGE_TAG:?set APP_IMAGE_TAG}
    command: ["alembic", "upgrade", "head"]
    restart: "no"
    depends_on:
      db:
        condition: service_healthy

  app:
    image: ghcr.io/example/app:${APP_IMAGE_TAG:?set APP_IMAGE_TAG}
    depends_on:
      app-migrate:
        condition: service_completed_successfully
```

Backup and restore:

```bash
docker compose exec -T db pg_dump -U app_user -Fc app > app_$(date +%Y%m%d_%H%M%S).dump
docker compose exec -T db pg_restore -U app_user -d app_restore_check --clean --if-exists < app_20260101_020000.dump
```

Role and database (the infra repo owns this, idempotent):

```sql
-- Run by the infra script. Set the password from the VPS .env, never in a file.
SELECT 'CREATE ROLE app_user LOGIN NOSUPERUSER NOCREATEDB'
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'app_user')\gexec
SELECT 'CREATE DATABASE app OWNER app_user'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'app')\gexec
```

## 8. Validation requirements

- `grep -rn "create_all\|CREATE TABLE IF NOT EXISTS\|ALTER TABLE .* IF NOT EXISTS" app/` returns nothing (`DB-M02`).
- `ls alembic/versions | grep -vE '^[0-9]{4}_[a-z0-9_]+\.py$|__pycache__|^__'` returns nothing (`DB-M03`).
- `grep -n "alembic" Dockerfile docker-compose*.yml` shows alembic only in the migrate service, never in an app `CMD` (`DB-M05`).
- `uv run alembic heads` prints exactly one head.
- `docker compose config` shows no `ports:` entry for the database in the production file (`DB-M11`).
- The administration guide has a backup section and a dated restore test (`DB-M09`, `DB-M10`).
- `GET /health/ready` returns 503 when the database is stopped (`DB-M08`).

## 9. Source references

- math-racers, solfeo-exercises, portuguese-expenses: sequential migration names (`0001` to `0014` in portuguese-expenses)
- family-assistant: one-shot migrate service in `deploy/web-folders/`, `backend/alembic/`
- family-archive: `pg_advisory_lock` entrypoint, `docs/03-infra-improvements.md`
- budget-site, ideal-city-finder: SQLAlchemy async plus Alembic
- web-folders: `deploy-one-db.sh` (`ensure_role_db`), `sites.yaml` `db:` blocks, `postgres-shared/`
- reminders2-app: `docs/operations.md` (manual backup commands)
- movie-catalog: audit that rates migration in `CMD` as P1
- Decisions: D-14, D-16, D-17, D-18, D-19, D-20, D-21, D-22, D-23, D-26
