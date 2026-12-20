---
name: postgres-integration
description: Adds and maintains optional PostgreSQL support in a platform app - SQLAlchemy 2 async with asyncpg, typed Mapped models, Alembic migrations run as a one-shot job, one database and role per app, connection pooling, transactions, health readiness, backup and restore, and integration tests on real PostgreSQL. Use when the user says "add a database", "add a migration", "set up Alembic", "PostgreSQL for this app", "backup the database", or when startup DDL or create_all must be removed.
---

# postgres-integration

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Rules: `<platform>/standards/database.md`. Backup commands: `references/backup-restore.md`.

## When to use
- The app needs persistent relational data, or an existing database needs migrations, health checks or backup.

## When NOT to use
- The app has no persistent relational data. PostgreSQL is optional (D-16): do not add it "just in case".

## Inputs to collect
- App name (gives database `<app>` and role `<app>_user`), shared VPS or standalone, production PostgreSQL major version (default: same as web-folders, see `<platform>/config/infrastructure.example.yaml`).

## Procedure
1. Prefer scaffolding with `--db`: `<platform>/scripts/scaffold.sh ... --db`. For an existing project, copy the db parts from `<platform>/templates/python-service/` (the `__db__` directories).
2. Dependencies: `uv add sqlalchemy[asyncio] asyncpg alembic`. Models use `Mapped[]` types (D-17).
3. Session: one async engine per process, `async_sessionmaker`, session per request or unit of work. Set pool size explicitly and keep it small (pool size times replicas must stay below the server limit). One transaction per unit of work; commit in the service layer, not the router.
4. Migrations: `alembic revision --autogenerate -m "short description"`; rename file to `NNNN_short_description.py`; review the SQL; one schema change per migration; seed data idempotent (D-18).
5. No `create_all`, no startup DDL, no `ALTER TABLE ... IF NOT EXISTS` in code (D-17).
6. Run migrations as a one-shot `<app>-migrate` compose service gated with `service_completed_successfully`, or an advisory lock when a single container exists. Never inside the app `CMD` (D-19).
7. Health: `/health/live` has no dependency; `/health/ready` checks the database (D-22).
8. Provisioning: the infra repo creates database and role (D-20, see `<platform>/standards/infrastructure.md`; the `vps-deployment` skill has the compose steps). Variables `<APP>_POSTGRES_DB`, `<APP>_POSTGRES_USER`, `<APP>_POSTGRES_PASSWORD`; the password has no default. Role is not superuser, no CREATEDB. Do not publish the database port in production (D-26).
9. Tests: real PostgreSQL, `_test` database guard, migration tests (D-12, D-14).
10. Backup: document `pg_dump -Fc` and `pg_restore`; test a restore once (D-23). A schedule is an open item unless the infra provides one.

## Decision points
- Existing sync code (psycopg3) may stay; do not rewrite without the owner's request (D-17 alternative).
- Destructive migrations (drop column/table): require explicit user confirmation and a backup first.

## Rules that matter most
- D-17, D-19, D-20, D-22, D-23 in `<platform>/standards/database.md`.
- Never print connection strings with passwords. Never run migrations against production from a laptop.

## Validation
```
uv run alembic upgrade head   # on an empty *_test database
uv run alembic check
uv run pytest -m integration
```
Then `<platform>/scripts/validate.sh <project>`.

## Hand-offs
Hand-offs: none (leaf skill).
