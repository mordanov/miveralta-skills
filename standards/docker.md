# Docker standard

## 1. Purpose

Build small, non-root, healthy images and write compose files that fail fast and never destroy data.

## 2. Scope

Applies to every Dockerfile and compose file in app repositories. This file is the only owner of Docker and compose detail. Deploy mechanics are in `standards/cicd.md`. VPS and nginx are in `standards/infrastructure.md`. Secret policy is in `standards/security.md`. Database service rules are in `standards/database.md`.

## 3. Mandatory requirements

- `DOCKER-M01 [D-24]` The Dockerfile MUST be multi-stage. The final image MUST NOT contain compilers.
- `DOCKER-M02 [D-24]` The final image MUST run as a non-root numeric user (uid 10001) set with `USER`.
- `DOCKER-M03 [D-24]` The base image tag MUST be pinned (for example `python:3.12-slim`). The Python version MUST match `PY-M01`.
- `DOCKER-M04 [D-24]` `CMD` MUST use exec form. The image MUST set `PYTHONUNBUFFERED=1` and `PYTHONDONTWRITEBYTECODE=1`.
- `DOCKER-M05 [D-24]` The image MUST NOT take secrets as build args. It MUST NOT use `--reload`. It MUST NOT run migrations in `CMD` (see `DB-M05`).
- `DOCKER-M06 [D-24]` `.dockerignore` MUST be an allow-list (exclude all, then include what the build needs).
- `DOCKER-M07 [D-25]` Every long-running service MUST have a `HEALTHCHECK` or compose `healthcheck` that does not need `curl`. Web services use a Python `urllib` call. Bots use a heartbeat file check.
- `DOCKER-M08 [D-26]` Compose files MUST NOT have a `version:` key. Services MUST set `restart: unless-stopped`, use `depends_on` with `condition: service_healthy`, and use named volumes.
- `DOCKER-M09 [D-26]` Secrets in compose MUST use `${VAR:?message}`. They MUST NOT have `change-me` or any other default, including database passwords. Only non-secret values (database name, user, log level) may have defaults.
- `DOCKER-M10 [D-26]` Services behind a proxy MUST use `expose`, not `ports`. Production compose MUST NOT publish database ports. See also `SEC-M15`.
- `DOCKER-M11 [D-26]` Services MUST have log rotation (`json-file` with `max-size` and `max-file`).
- `DOCKER-M12 [D-28]` Deploy and maintenance scripts MUST NOT run `docker compose down -v`, `docker volume prune` or `docker system prune --volumes`. They MUST NOT restart services other than the target app.
- `DOCKER-M13 [D-29]` Compose file roles follow `ARCH-M02`: dev compose in the app repo, shared-VPS files in `deploy/web-folders/`.

## 4. Recommended practices

- `DOCKER-R01 [D-27]` Production services SHOULD use `read_only: true` with `tmpfs` for writable paths, `cap_drop: [ALL]`, `security_opt: [no-new-privileges:true]` and `mem_limit`.
- `DOCKER-R02 [D-21]` The PostgreSQL image tag SHOULD be pinned and match production. See `DB-R01`.
- `DOCKER-R03 [D-24]` Build SHOULD install from the lock with `uv sync --frozen --no-dev`. See `PY-M02`.

## 5. Optional practices

- `DOCKER-O01 [D-24]` A project MAY pin the base image by digest (solfeo-exercises).
- `DOCKER-O02 [D-27]` An app that needs a writable root file system MAY skip `read_only` and SHOULD document why.

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| Root user in the final image | most repos | `USER 10001`. |
| `gcc` in the final image | several repos | Build in a builder stage. |
| `--reload` in production `CMD` | google-timeline | Plain `uvicorn` command. |
| Explicit `COPY` list that broke builds | file-uploader-bot, fuel-weather-bot | `COPY app/ app/` with an allow-list `.dockerignore`. |
| Healthcheck with `curl` the image does not contain | family-archive | Python `urllib` check. |
| Only 5 of about 55 services have healthchecks | web-folders shared compose | One check per service. |
| `change-me-*` defaults | several repos | `${VAR:?}`. |
| Published DB ports | label-system, ideal-city-finder | Internal network. |
| Obsolete `version:` key | news-site, movie-catalog | Remove it. |
| `:latest` only, 43 places | web-folders shared compose | `sha-` tags (`standards/cicd.md`). |

## 7. Implementation examples

Dockerfile:

```dockerfile
FROM python:3.12-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /usr/local/bin/uv
WORKDIR /build
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY app/ app/
RUN uv sync --frozen --no-dev

FROM python:3.12-slim AS runtime
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PATH="/app/.venv/bin:$PATH"
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
COPY --from=builder --chown=10001:10001 /build/.venv /app/.venv
COPY --from=builder --chown=10001:10001 /build/app /app/app
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live')"]
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
```

`.dockerignore` allow-list:

```text
*
!pyproject.toml
!uv.lock
!app/
!alembic/
!alembic.ini
```

Compose excerpt:

```yaml
x-logging: &logging
  driver: json-file
  options: { max-size: "10m", max-file: "3" }

services:
  app:
    image: ghcr.io/example/app:${APP_IMAGE_TAG:?set APP_IMAGE_TAG}
    restart: unless-stopped
    environment:
      JWT_SECRET: ${APP_JWT_SECRET:?set APP_JWT_SECRET}
    expose: ["8000"]
    depends_on:
      db: { condition: service_healthy }
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    mem_limit: 512m
    logging: *logging
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live')"]
      interval: 30s
      timeout: 5s
      retries: 3
  db:
    image: postgres:18
    restart: unless-stopped
    volumes: [pgdata:/var/lib/postgresql/data]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER}"]
      interval: 10s
      retries: 5
volumes:
  pgdata:
```

Bot heartbeat check (the job writes the file every minute):

```yaml
healthcheck:
  test: ["CMD", "python", "-c", "import os,time,sys; sys.exit(0 if time.time()-os.path.getmtime('/tmp/heartbeat')<180 else 1)"]
```

## 8. Validation requirements

- `docker compose config -q` passes with required variables set, and fails when `${VAR:?}` variables are missing (`DOCKER-M09`).
- `grep -n "^version:" docker-compose*.yml` returns nothing (`DOCKER-M08`).
- `docker image inspect <image> --format '{{.Config.User}}'` prints `10001` (`DOCKER-M02`).
- `docker run --rm <image> sh -c 'command -v gcc'` finds nothing (`DOCKER-M01`).
- `grep -n "CMD" Dockerfile` shows exec form and no `alembic` or `--reload` (`DOCKER-M04`, `DOCKER-M05`).
- `docker compose ps` shows `healthy` for each service (`DOCKER-M07`).
- `grep -rn "down -v\|volume prune\|--volumes" scripts/ .github/` returns nothing (`DOCKER-M12`).
- `hadolint Dockerfile` passes when hadolint is installed. `scripts/validate.sh` runs the greps above when available.

## 9. Source references

- family-assistant: `backend/Dockerfile` (3 stages, uid 10001, `USER`, urllib healthcheck)
- math-racers: non-root image
- solfeo-exercises: digest pins, `compose.prod.yaml` (hardening), `x-logging`
- movie-catalog: `${VAR:?required}`
- reminders2-app: compose with required variables
- web-folders: `docker-compose.yaml`, `deploy-one-db.sh` (`up -d --no-deps <svc>`)
- Decisions: D-21, D-24, D-25, D-26, D-27, D-28, D-29
