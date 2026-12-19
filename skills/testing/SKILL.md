---
name: testing
description: Designs and writes pytest tests for platform projects - unit versus integration split, asyncio auto mode, markers, real PostgreSQL instead of SQLite, fixtures with a _test database guard, mocking only external services, test isolation, migration tests and CI test jobs. Reports coverage without mandating a percentage. Use when adding or fixing tests, setting up pytest config or conftest, testing database code, mocking Telegram/HTTP/OpenAI, or when tests are flaky or fail only in CI.
---

# testing

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Rules: `<platform>/standards/testing.md`. Examples: `references/patterns.md`.

## When to use
- Adding, repairing or structuring tests; configuring pytest; making CI run tests.

## When NOT to use
- Pure production-code design with no test change.

## Inputs to collect
- Does the app use PostgreSQL? Does it call external systems (HTTP API, Telegram, OpenAI, S3)? Is it async?

## Procedure
1. Check `pyproject.toml` has: `asyncio_mode = "auto"`, `testpaths = ["tests"]`, markers `unit` and `integration` (D-11). Template: `<platform>/templates/python-service/pyproject.toml`.
2. Place tests in `tests/unit/` (no I/O, fast) and `tests/integration/` (database, real wiring). Mark each test.
3. Test first what matters: business logic, permission boundaries, migrations, external-integration boundaries (D-13).
4. Database apps: use real PostgreSQL of the production major version (CI service container or testcontainers). Never SQLite as a substitute. Add the fixture that refuses a database name not ending in `_test` (D-12). See `references/patterns.md`.
5. Mock only external systems. Do not mock your own services or repositories in integration tests.
6. Isolate tests: each test creates its data and rolls back or truncates; no order dependence; no network; no real clock where time matters (inject or freeze).
7. Migration tests: `alembic upgrade head` on an empty database, `alembic check`, single-head check (D-14). Hand-written details are in the database standard.
8. Coverage: report with `--cov --cov-report=term-missing`. Do NOT add a numeric `--cov-fail-under` unless the owner wants one; then record the number and reason in the project `CLAUDE.md` (D-13).
9. Run unit then integration locally. Make CI run both (job `test` in `ci-cd.yml`).

## Decision points
- PostgreSQL absent: skip the database fixtures and migration tests. Do not add a database for tests.
- Bot tests: handler-level with `AsyncMock` (see `<platform>/standards/telegram-bots.md`).
- Contract tests (OpenAPI snapshot) are optional for single-component apps (D-15).

## Rules that matter most
- D-11, D-12 mandatory. Never write coverage-chasing tests that assert nothing.
- A flaky test is a defect: fix cause (shared state, time, order), do not add retries.
- Never put real secrets or tokens in fixtures.

## Validation
```
uv run pytest -m unit
uv run pytest -m integration
<platform>/scripts/test.sh <project>
```
Report real pass/fail counts; say so if integration tests could not run (no PostgreSQL available).

## Hand-offs
Hand-offs: none (leaf skill).
