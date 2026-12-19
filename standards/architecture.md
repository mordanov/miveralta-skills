# Architecture standard

## 1. Purpose

Define how a small Python service is structured, how it is deployed, and how it talks to its clients. The goal is a simple layout that Claude Code and the owner can read fast and change safely.

## 2. Scope

Applies to every FastAPI service, worker and bot in the platform. Bot-specific structure is in `standards/telegram-bots.md`. Frontend conventions are out of scope (D-74). Docker, nginx, CI and database details live in their own standards.

## 3. Mandatory requirements

- `ARCH-M01 [D-30]` A project MUST choose its deployment mode first: **shared VPS mode** or **standalone mode**. It MUST stay independently deployable in both modes. Mode details: `standards/infrastructure.md`.
- `ARCH-M02 [D-29]` The app repository `docker-compose.yml` MUST be for local development and standalone mode. Dev-only settings MUST go in `docker-compose.override.yml`. Shared-VPS integration files MUST live in `deploy/web-folders/`. Compose rules: `standards/docker.md`.
- `ARCH-M03 [D-22]` Every HTTP service MUST expose `GET /health/live` (no dependencies) and `GET /health/ready` (checks the database when one is used). It MAY keep `GET /health` as an alias when the infra manifest uses it.
- `ARCH-M04 [D-09]` APIs MUST return stable machine error codes, for example `{"error": "USERNAME_TAKEN"}`. The backend MUST NOT return translated text. The backend MUST NOT echo exception text to users. It MUST log the exception with a request id.
- `ARCH-M05 [D-10]` Async handlers MUST NOT run blocking I/O. Use async drivers, or `asyncio.to_thread` for blocking calls.
- `ARCH-M06 [D-31]` A change for one app MUST NOT edit another app's template, volume or service in a shared infrastructure repository. Add new files or new entries only.
- `ARCH-M07 [D-69]` The platform MUST NOT overwrite `.specify/` or `specs/`. Spec-driven tools may coexist.

## 4. Recommended practices

- `ARCH-R01 [D-05]` Services SHOULD use the package `app/` with `api/`, `services/`, `repositories/`, `models/`, plus `config.py`, `logging.py` and `main.py`.
- `ARCH-R02 [D-05]` `main.py` SHOULD provide a `create_app()` factory.
- `ARCH-R03 [D-05]` Routers SHOULD contain no business logic. They SHOULD parse input, call a service and map the result.
- `ARCH-R04 [D-05]` Services SHOULD NOT import FastAPI.
- `ARCH-R05 [D-15]` Cross-component APIs SHOULD have a contract test (OpenAPI snapshot or shared JSON contract). Test rules: `standards/testing.md`.
- `ARCH-R06 [D-68]` Architecture decisions SHOULD be recorded in `docs/decision-log.md`. Larger ones MAY use ADRs.

## 5. Optional practices

- `ARCH-O01 [D-05]` A service under about 500 lines MAY use a flat layout.
- `ARCH-O02 [D-05]` A service MAY use feature packages instead of layers (google-timeline style).
- `ARCH-O03 [D-69]` A project MAY use spec-driven tools (`.specify`, superpowers plans) next to the platform.

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| Static `/health` that checks nothing | budget-site, movie-catalog | Split live and ready (`ARCH-M03`). |
| Translated strings in API errors | ideal-city-finder | Return codes. Translate in the client (`ARCH-M04`). |
| `"Search failed: {e}"` sent to the user | file-uploader-bot | Log with request id. Send a generic message. |
| Sync `psycopg2` in async handlers | flight-search-bot | Use async driver or `to_thread` (`ARCH-M05`). |
| Sync `requests` in an async webhook | poetry-site | Use `httpx.AsyncClient`. |
| Two compose models mixed, causing drift | movie-catalog, budget-site | Split dev compose and `deploy/web-folders/` (`ARCH-M02`). |
| All handlers in one 450-line file | flight-search-bot, file-uploader-bot | One module per feature. |

## 7. Implementation examples

Layout:

```text
app/
  main.py          # create_app(), wiring only
  config.py        # Settings (see standards/python.md)
  logging.py
  api/             # routers
  services/        # business logic
  repositories/    # database access
  models/
deploy/web-folders/  # compose snippet, sites snippet, nginx templates
docker-compose.yml
docker-compose.override.yml
tests/
```

Health endpoints:

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()


@router.get("/health/live")
async def live() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready")
async def ready(session: AsyncSession = Depends(get_session)) -> dict[str, str]:
    try:
        await session.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="NOT_READY") from exc
    return {"status": "ok"}
```

Error code:

```python
class AppError(Exception):
    def __init__(self, code: str, status: int = 400) -> None:
        self.code, self.status = code, status


@app.exception_handler(AppError)
async def app_error(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse({"error": exc.code}, status_code=exc.status)
```

Blocking call in async code:

```python
result = await asyncio.to_thread(blocking_client.fetch, url)
```

## 8. Validation requirements

- `curl -fsS http://127.0.0.1:8000/health/live` and `/health/ready` return 200 in the running container (`ARCH-M03`).
- `grep -rn "os.environ\|requests\.\(get\|post\)\|psycopg2" app/` finds no hit in async code paths (`ARCH-M05`).
- `grep -rn "from fastapi" app/services/` finds nothing (`ARCH-R04`).
- A test asserts that an error response has an `error` code and no exception text (`ARCH-M04`).
- `docker compose config` passes for the dev compose file. `deploy/web-folders/` exists in shared-VPS projects (`ARCH-M02`).
- `scripts/validate.sh` runs these checks when the platform provides it.

## 9. Source references

- family-assistant: `backend/app/` (factory), `backend/app/core/logging.py`, `contracts/openapi.json`, `deploy/web-folders/`
- budget-site, portuguese-expenses: layered `app/` layout
- google-timeline: feature packages
- solfeo-exercises: `.github/instructions/backend.instructions.md` (error codes, layer rule)
- fuel-weather-bot: `handlers/` package
- web-folders: `ADD_NEW_SITE.MD`, `documentation/onboarding.md`
- Decisions: D-05, D-09, D-10, D-15, D-22, D-29, D-30, D-31, D-68, D-69, D-74
