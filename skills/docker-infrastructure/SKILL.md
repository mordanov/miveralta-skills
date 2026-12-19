---
name: docker-infrastructure
description: Creates and reviews Dockerfiles and docker-compose files for platform apps - multi-stage builds, non-root uid 10001, pinned base image, HEALTHCHECK without curl, required secrets with ${VAR:?}, networks, named volumes, log rotation, one-shot migrate service, hardening, and independent deployability in shared VPS or standalone mode. Use when the user says "write a Dockerfile", "add docker compose", "container keeps restarting", "add a healthcheck", "harden the container", or "add a worker service".
---

# docker-infrastructure

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Rules: `<platform>/standards/docker.md`. Templates: `<platform>/templates/docker-compose/` and `<platform>/templates/python-service/Dockerfile`.

## When to use
- New or changed Dockerfile or compose file; container health, restart or volume problems.

## When NOT to use
- Nginx routing (separate skill area), CI workflow, VPS deploy script.

## Inputs to collect
- App type, port, shared VPS or standalone, uses PostgreSQL?, needs writable paths?, worker?

## Procedure
1. Start from the template; do not write a Dockerfile from scratch.
2. Dockerfile (D-24): multi-stage, no compilers in the final image, numeric non-root user (uid 10001) with `USER`, pinned base tag matching the project Python version (D-01), exec-form `CMD`, `PYTHONUNBUFFERED=1`, `PYTHONDONTWRITEBYTECODE=1`, install with `uv sync --frozen --no-dev`, no secrets in build args, no `--reload`, no migrations in `CMD`. `.dockerignore` as an allow-list.
3. Healthcheck without curl (D-25): `python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live')"`. Bots: heartbeat-file check.
4. Compose (D-26): no `version:` key; secrets as `${VAR:?message}`; `restart: unless-stopped`; `depends_on` with `condition: service_healthy`; named volumes; `expose` not `ports` behind a proxy; no published database port in production; `json-file` log rotation.
5. Migrations as a one-shot `<app>-migrate` service (D-19).
6. Roles of files (D-29): repo `docker-compose.yml` (+ override) is for development and standalone; shared-VPS integration files go in `deploy/web-folders/`.
7. Optional hardening (D-27): `read_only: true` + `tmpfs`, `cap_drop: [ALL]`, `no-new-privileges`, `mem_limit`. Skip if the app needs a writable root; note the reason.
8. Independent deployability: the app can start, stop and roll back without touching other apps. No shared volumes with other apps, no `docker.sock` mount (D-49).
9. Build and check (Validation).

## Decision points
- Worker service: add only if asked; same image, different command, own healthcheck.
- Standalone mode: include its own PostgreSQL service only when `--db`; pin the image tag (D-21).

## Rules that matter most
- D-24, D-25, D-26, D-28, D-49 (`<platform>/standards/docker.md`).
- Never run `docker compose down -v`, `docker volume prune` or `docker system prune --volumes`. Restart only the target app (D-28).

## Validation
```
docker compose config -q
docker build -t <app>:check .
docker run --rm --entrypoint id <app>:check     # must not be uid 0
<platform>/scripts/validate.sh <project>
```
If Docker is not available, say that the build was not run.

## Hand-offs
Hand-offs: none (leaf skill).
