---
name: python-development
description: Writes and structures Python 3.12 code under the platform conventions - uv and pyproject.toml, ruff, mypy strict, app/ layered layout with create_app factory, pydantic-settings configuration, JSON stdout logging, stable error codes, and non-blocking async code. Use when creating or changing Python modules, adding FastAPI endpoints or services, configuring ruff/mypy/uv, handling settings and secrets, adding logging or error handling, or fixing blocking calls in async code.
---

# python-development

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Rules live in `<platform>/standards/python.md` (and `security.md` for secrets). This skill says what to do; read the standard for the exact rule text.

## When to use
- Writing or refactoring Python application code, tooling config or settings.

## When NOT to use
- Test design, database code and bot handlers have their own rules in `<platform>/standards/testing.md`, `database.md` and `telegram-bots.md`.

## Inputs to collect
- App type (service or bot), whether PostgreSQL and async I/O are used, existing Python version.

## Procedure
1. Check the Python minor version is the same in `pyproject.toml`, CI and Dockerfile (D-01). Default 3.12.
2. Dependencies: `pyproject.toml` (PEP 621), `uv.lock` committed, dev tools in `[dependency-groups] dev`. Add with `uv add`, never edit the lock by hand (D-02).
3. Lint and format: ruff only, line length 100, rule set from D-03. Types: mypy strict with pydantic plugin (D-04). Copy the config from `<platform>/templates/python-service/pyproject.toml`.
4. Layout: `app/` with `api/` -> `services/` -> `repositories/`, `models/`, `config.py`, `logging.py`, `main.py` with `create_app()` (D-05). Routers hold no business logic. Services do not import FastAPI. Tiny services (under about 500 lines) may stay flat.
5. Configuration: one cached `Settings` (pydantic-settings). Secrets are `SecretStr` with no default. No `os.environ` outside `config.py`. Update `.env.example` (names only) with each new variable (D-06, D-07).
6. Logging: stdlib `logging`, JSON to stdout, `LOG_LEVEL` from env, request id in a `ContextVar`, redact secret-like keys (D-08).
7. Errors: APIs return stable codes such as `{"error": "USERNAME_TAKEN"}`; never return exception text; log the exception with the request id (D-09).
8. Async: no blocking I/O in async handlers. Use async drivers or `asyncio.to_thread` (D-10).
9. Run the checks (Validation). Fix before reporting.

## Decision points
- PostgreSQL, nginx, i18n and workers are OPTIONAL. Do not add them while writing Python code unless the project already has them or the user asked.
- Relaxed mypy for an I/O adapter module: allowed per module with a comment (D-04).

## Rules that matter most
- Mandatory: D-01, D-02, D-03, D-06, D-07, D-09, D-10 in `<platform>/standards/python.md`.
- Never log or echo secrets. Never default a secret to a fake value (D-06).
- Production must refuse weak or missing secrets at startup (fail closed).

## Validation
```
uv run ruff check . && uv run ruff format --check . && uv run mypy .
<platform>/scripts/lint.sh <project>
```
In a scaffolded project use `./scripts/check.sh`.

## Hand-offs
Hand-offs: none (leaf skill).
