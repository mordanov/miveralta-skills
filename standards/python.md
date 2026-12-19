# Python standard

## 1. Purpose

Give every Python project the same language version, dependency management, lint rules, configuration and logging. One setup removes per-project decisions.

## 2. Scope

Applies to all Python code in apps, services and bots. Test layout is in `standards/testing.md`. Secret handling is in `standards/security.md`. Docker install steps are in `standards/docker.md`.

## 3. Mandatory requirements

- `PY-M01 [D-01]` A project MUST use one Python minor version in `pyproject.toml`, CI and Docker. The default is 3.12. 3.13 is allowed for a new app when all dependencies support it.
- `PY-M02 [D-02]` A project MUST use `pyproject.toml` (PEP 621) and **uv** with a committed `uv.lock`. Docker MUST install from the lock (`uv sync --frozen --no-dev`).
- `PY-M03 [D-02]` Runtime and dev dependencies MUST be separate (`[dependency-groups] dev`).
- `PY-M04 [D-03]` **Ruff** MUST be the only linter and formatter. CI MUST run `ruff check` and `ruff format --check`.
- `PY-M05 [D-03]` Ruff MUST use `line-length = 100` and the rules `E,F,W,I,N,UP,B,A,C4,SIM,ASYNC,S,RUF`. It MUST ignore `B008` (FastAPI `Depends`) and `S101` in tests only.
- `PY-M06 [D-06]` Configuration MUST be one `Settings` class (pydantic-settings), cached with `lru_cache`.
- `PY-M07 [D-06]` Secrets MUST be `SecretStr` with no default. A missing secret MUST stop startup. Production MUST refuse weak secrets.
- `PY-M08 [D-06]` Code MUST NOT read `os.environ` outside `config.py`.
- `PY-M09 [D-06]` `.env.example` MUST list every variable name with comments. It MUST hold names only, no real values.
- `PY-M10 [D-07]` App code MUST use plain variable names. In a shared infra `.env`, each app MUST use the prefix `<APP>_`. The compose file maps prefixed names to plain names.
- `PY-M11 [D-08]` Logs MUST go to stdout, take the level from `LOG_LEVEL`, and MUST NOT contain secrets.
- `PY-M12 [D-10]` Async code MUST NOT block the event loop. See `ARCH-M05`.

## 4. Recommended practices

- `PY-R01 [D-04]` Projects SHOULD run **mypy strict** with the pydantic plugin in CI. Relax only per module, with a comment.
- `PY-R02 [D-08]` Logs SHOULD be JSON lines with a `request_id` from a `ContextVar` (reuse `X-Request-ID` from nginx) and redaction of keys matching `password|secret|token|key`.
- `PY-R03 [D-41]` `pre-commit` SHOULD mirror CI (ruff, ruff-format, mypy, secret scan).
- `PY-R04 [D-67]` Commits SHOULD follow Conventional Commits. Work SHOULD use `feat/...` and `fix/...` branches and pull requests into `main`.

## 5. Optional practices

- `PY-O01 [D-08]` A project MAY use `structlog` instead of stdlib `logging`.
- `PY-O02 [D-02]` An existing project MAY keep exact-pinned `requirements.txt` plus `requirements-dev.txt`, or Poetry. New projects use uv.
- `PY-O03 [D-04]` I/O adapters MAY use a documented relaxed mypy mode.
- `PY-O04 [D-05]` A tiny script under about 500 lines MAY use a flat layout.

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| Version drift: 3.12 Docker, 3.13 CI | family-kitchen-recipes | One version everywhere (`PY-M01`). |
| 3.11 CI, 3.13 Docker | poetry-site | Same. |
| `>=` ranges, no lock | doc-forge, home-resource-consumption, math-racers | Commit `uv.lock`. |
| `SECRET_KEY="super-secret-key"` default | budget-site, news-site, family-kitchen-recipes, movie-catalog | `SecretStr`, no default. |
| Lint config that CI does not run | home-resource-consumption | Run ruff in CI (`PY-M04`). |
| Black + isort + flake8 together | portuguese-expenses | Ruff only. |
| Unprefixed env names in a shared `.env` | poetry-site | `<APP>_` prefix. |
| Plain-text `basicConfig` without request id | most repos | JSON logs (`PY-R02`). |

## 7. Implementation examples

`pyproject.toml` (ruff, mypy, pytest):

```toml
[project]
name = "myapp"
requires-python = ">=3.12,<3.13"
dependencies = ["fastapi", "pydantic-settings", "uvicorn"]

[dependency-groups]
dev = ["pytest", "pytest-asyncio", "pytest-cov", "ruff", "mypy"]

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "W", "I", "N", "UP", "B", "A", "C4", "SIM", "ASYNC", "S", "RUF"]
ignore = ["B008"]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101"]

[tool.mypy]
strict = true
plugins = ["pydantic.mypy"]
```

`config.py`:

```python
from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: str = "development"
    log_level: str = "INFO"
    database_url: SecretStr  # no default: startup fails when missing
    jwt_secret: SecretStr


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

`.env.example` (names only):

```dotenv
# Required. Generate with: python -c "import secrets; print(secrets.token_urlsafe(48))"
JWT_SECRET=
DATABASE_URL=
LOG_LEVEL=INFO
```

Commands:

```bash
uv sync --frozen
uv run ruff check . && uv run ruff format --check .
uv run mypy app
```

## 8. Validation requirements

- `uv lock --check` passes and `uv.lock` is committed (`PY-M02`).
- `uv run ruff check .` and `uv run ruff format --check .` pass (`PY-M04`).
- `grep -n "line-length = 100" pyproject.toml` and the rule list match `PY-M05`.
- `grep -rn "os.environ\|os.getenv" app/ | grep -v config.py` returns nothing (`PY-M08`).
- Python version in `pyproject.toml`, `.github/workflows/ci-cd.yml` and `Dockerfile` is the same (`PY-M01`). `scripts/validate.sh` checks this when available.
- `.env.example` lists every field of `Settings` (`PY-M09`).
- `uv run mypy app` passes when mypy is enabled (`PY-R01`).

## 9. Source references

- family-assistant: `backend/pyproject.toml`, `backend/app/core/logging.py`
- doc-forge, math-racers, home-resource-consumption, reminders2-app: ruff line length 100
- ideal-city-finder: `uv.lock`, `uv sync --frozen`
- solfeo-exercises: `pyproject.toml`, `uv.lock`, pre-commit
- portuguese-expenses, google-timeline: secrets without default
- family-archive, news-site, fitstars: env prefixes
- Decisions: D-01, D-02, D-03, D-04, D-06, D-07, D-08, D-10, D-41, D-67
