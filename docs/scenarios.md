# Simulated scenarios

Each scenario was run with `scripts/scaffold.sh` into a temporary directory. Then `uv lock`, `uv sync` and `./scripts/check.sh` ran inside the result (through `scripts/test.sh --full`). Nothing was deployed, and no container was started. Docker image builds and the compose stack were **not** run.

Skill selection below is the expected route. It was not tested with a live Claude Code session.

## A. FastAPI + PostgreSQL + Docker Compose + HTTPS through shared nginx

Command: `scripts/scaffold.sh python-service DIR --name notes-api --db --public --domain notes.example.com`

| Item | Expected |
|---|---|
| Skills | `project-bootstrap`, then `python-development`, `testing`, `postgres-integration`, `docker-infrastructure`, `nginx-integration`, `cicd-setup`, `vps-deployment`, `technical-documentation` |
| Standards | architecture, python, testing, database, docker, infrastructure, cicd, security, documentation |
| Generated | `app/` with health, config, db, models; Alembic `0001_initial`; Dockerfile; compose; `ci-cd.yml`; three nginx templates and `sites.snippet.yaml` in `deploy/web-folders/`; three docs |
| Owner configuration | `config/infrastructure.yaml`; GitHub secrets `VPS_*` and the `production` environment; DNS for the domain; the infra-repo change from `deploy/web-folders/README.md` |
| Validation run | scaffold OK; no unreplaced tokens; `uv lock`, `uv sync`, `check.sh` pass (see Results) |
| Not run | image build, compose up, migrations against PostgreSQL, nginx `-t`, certificate issue, deploy |

## B. Telegram bot, polling, PostgreSQL, shared VPS

Command: `scripts/scaffold.sh telegram-bot DIR --name helper-bot --db`

| Item | Expected |
|---|---|
| Skills | `project-bootstrap`, `telegram-bot-development`, `python-development`, `testing`, `postgres-integration`, `internationalization`, `docker-infrastructure`, `cicd-setup`, `vps-deployment`, `technical-documentation` |
| Not needed | `nginx-integration` (polling has no inbound HTTP) |
| Standards | telegram-bots, python, testing, database, docker, infrastructure, cicd, security, internationalization, documentation |
| Generated | `app/` with handlers, access allow-list, i18n (`en`, `ru`), heartbeat health file, error handler; Alembic; compose and worker snippets; three docs |
| Owner configuration | `TELEGRAM_BOT_TOKEN` in the VPS `.env`, the allow-list variable, one poller per token |
| Not run | a real Telegram connection; image build; migrations |

## C. Small app, no database, no public access

Command: `scripts/scaffold.sh python-service DIR --name tiny-tool`

| Item | Expected |
|---|---|
| Skills | `project-bootstrap`, `python-development`, `testing`, `docker-infrastructure`, `technical-documentation`; `cicd-setup` and `vps-deployment` only if it runs on the VPS |
| Not needed | `postgres-integration`, `nginx-integration`, `internationalization` |
| Generated | no Alembic, no `db.py`, no nginx templates, no `sites.snippet.yaml`; three docs |
| Gap found | `scaffold.sh` always adds `ci-cd.yml` and `deploy-web.sh`. A tool that never deploys has to delete them. A `--no-deploy` flag would fix this. |

## Results (run 2026-12-19)

| Check | Result |
|---|---|
| `scripts/test.sh --full` | 33 passed, 0 failed |
| `check.sh` in A, B, C and a plain bot | pass |
| `validate-docs.sh --allow-placeholders` on A, B, C docs | 0 failures; warnings for TODO placeholders only |

## Gaps that apply to all scenarios

- Frontends are out of scope (D-74).
- The docs checker covers a subset of STE rules (D-64).
- shellcheck is not installed on the build machine, so shell scripts got `bash -n` only.
- The standards cite evidence from the source repositories. Webhook mode, plural and currency rules and the standalone reverse proxy have no repository precedent.
