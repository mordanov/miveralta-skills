# Testing standard

## 1. Purpose

Make tests catch real bugs and make them cheap to run in the same way in every project.

## 2. Scope

Applies to Python backend tests, bot tests and migration tests. CI job wiring is in `standards/cicd.md`. Database rules are in `standards/database.md`. Bot test method details are in `standards/telegram-bots.md`.

## 3. Mandatory requirements

- `TEST-M01 [D-11]` pytest config MUST be in `pyproject.toml` with `asyncio_mode = "auto"`, `testpaths = ["tests"]` and markers `unit` and `integration`.
- `TEST-M02 [D-11]` Tests MUST live in `tests/unit/` and `tests/integration/`.
- `TEST-M03 [D-11]` CI MUST run both unit and integration tests.
- `TEST-M04 [D-12]` An app that uses PostgreSQL MUST test against real PostgreSQL (CI service container or testcontainers) at the same major version as production. It MUST NOT use SQLite as a substitute.
- `TEST-M05 [D-12]` A database fixture MUST refuse database names that do not end in `_test`.
- `TEST-M06 [D-12]` Tests MUST mock only external systems (HTTP APIs, Telegram, OpenAI, S3). They MUST NOT mock the database or the project's own services in integration tests.
- `TEST-M07 [D-37]` Tests MUST pass before deploy. See `standards/cicd.md` (`CICD-M02`).

## 4. Recommended practices

- `TEST-R01 [D-13]` CI SHOULD report coverage (`--cov`, `term-missing`). No numeric gate is mandatory.
- `TEST-R02 [D-13]` A project that sets a coverage gate SHOULD record the number and the reason in its `CLAUDE.md`.
- `TEST-R03 [D-13]` Tests SHOULD cover first: critical business logic, permission boundaries, migrations, and external-integration boundaries.
- `TEST-R04 [D-14]` CI SHOULD run `alembic upgrade head` on an empty database, `alembic check` (model drift) and a heads check.
- `TEST-R05 [D-15]` Cross-component APIs SHOULD have contract tests (OpenAPI snapshot or shared JSON contract).
- `TEST-R06 [D-21]` The PostgreSQL major version in CI SHOULD equal production. See `DB-R01`.
- `TEST-R07 [D-61]` Bot tests SHOULD call handlers directly with `AsyncMock` objects and never touch the network. See `TG-R06`.

## 5. Optional practices

- `TEST-O01 [D-13]` A project MAY set a numeric coverage gate (if it follows `TEST-R02`).
- `TEST-O02 [D-12]` A project MAY use testcontainers instead of a CI service container.
- `TEST-O03 [D-15]` Single-component apps MAY skip contract tests.

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| Tests on SQLite while production is PostgreSQL | budget-site, family-kitchen-recipes, portuguese-expenses | Real PostgreSQL (`TEST-M04`). |
| Test files made to raise coverage (`test_coverage_gaps.py`) | portuguese-expenses | Test behavior and risk (`TEST-R03`). |
| Self-chosen gates with no data: 70, 80, 85, 90 | reminders2-app, doc-forge, home-resource-consumption | Report coverage. Record reason for any gate. |
| Tests and deploy as independent workflows | most app repos | `needs` gate (`standards/cicd.md`). |
| CI postgres 16 while production is 18 | family-assistant | Same major version. |

## 7. Implementation examples

pytest config:

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
addopts = "-ra --strict-markers"
markers = [
  "unit: fast tests with no external services",
  "integration: tests that use PostgreSQL or other services",
]
```

Database fixture with guard:

```python
import pytest
from sqlalchemy.ext.asyncio import create_async_engine


@pytest.fixture(scope="session")
async def engine(settings):
    url = settings.database_url.get_secret_value()
    if not url.rsplit("/", 1)[-1].split("?")[0].endswith("_test"):
        pytest.exit("Refusing to run: database name must end in _test")
    engine = create_async_engine(url)
    yield engine
    await engine.dispose()
```

CI test job excerpt (details: `standards/cicd.md`):

```yaml
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:18
        env:
          POSTGRES_USER: app
          POSTGRES_PASSWORD: app_test_password
          POSTGRES_DB: app_test
        options: >-
          --health-cmd "pg_isready -U app" --health-interval 5s
          --health-timeout 5s --health-retries 10
        ports: ["5432:5432"]
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - run: uv sync --frozen
      - run: uv run alembic upgrade head && uv run alembic check
      - run: uv run pytest -m "unit or integration" --cov=app --cov-report=term-missing
```

The password above is a throwaway value for a CI-only container. Never reuse it for real databases.

## 8. Validation requirements

- `uv run pytest --collect-only -q` lists tests under `tests/unit` and `tests/integration` (`TEST-M02`).
- `grep -n "asyncio_mode" pyproject.toml` returns `auto` (`TEST-M01`).
- `grep -rn "sqlite" tests/ pyproject.toml` returns nothing for PostgreSQL apps (`TEST-M04`).
- A test proves the `_test` guard rejects a non-test database name (`TEST-M05`).
- `.github/workflows/ci-cd.yml` has a `test` job with a PostgreSQL image tag equal to production (`TEST-M04`, `TEST-R06`).
- `uv run alembic upgrade head && uv run alembic check` pass on an empty database (`TEST-R04`).

## 9. Source references

- math-racers: markers and two CI stages
- file-uploader-bot: unit and integration jobs
- solfeo-exercises: real PostgreSQL, `solfeo_test` guard, migration checks in `.github/workflows/ci.yml`
- family-assistant: `contracts/openapi.json`, backend tests
- reminders2-app, home-resource-consumption: PostgreSQL in CI
- fitstars: `tv_contract.json`
- verdecora-bot, file-uploader-bot: `AsyncMock` bot tests
- Decisions: D-11, D-12, D-13, D-14, D-15, D-21, D-37, D-61
