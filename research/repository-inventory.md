# Repository inventory

Source directory: `/Users/aleksandr/Local/web-projects` (read only). Analysis date: 2026-12-19.
Method: four parallel read-only analyses (see `research/evidence/`). Each analysis read implementation files (Dockerfiles, compose, workflows, config, source) and used `git log` for history. Secret values were not read. No deploy script, container, migration or application was started.

## Scope

| Item | Count |
|---|---|
| Git repositories inspected | **26** |
| Non-repository items inspected at the source root | 7 (`.claude`, `.specify`, `.code-reviews`, `specs`, `local`, `exportToHTML`, root scripts and `.mcp.json`) |
| Excluded | `miveralta-skills` (this output repository) |

The source root is itself a git repository. It tracks few files; `.claude`, `.specify`, `CLAUDE.md` and `.idea` are ignored by its `.gitignore`.

## Repositories

Evidence file: G1 = `evidence/group1-infra.md`, G2 = `group2-bots.md`, G3 = `group3-web.md`, G4 = `group4-misc.md`. Dates are the last commit date in repository history.

| Repository | Type | Main stack | Commits | Last commit | Notes | Evidence |
|---|---|---|---|---|---|---|
| web-folders | Shared VPS infrastructure | Docker Compose (about 55 services), nginx, certbot, PostgreSQL 18.7 (+PostGIS, pgvector), bash | 274 | 2026-12-16 | `sites.yaml` manifest, deploy scripts, shared Postgres, no `CLAUDE.md` | G1 |
| family-kitchen-recipes | Web app | FastAPI, SQLAlchemy async, Alembic, React | 114 | 2026-12-07 | Meilisearch, OpenAI; `graphify-out/` committed | G1 |
| family-archive | Web app plus Android | FastAPI, S3 storage, Alembic, React, Kotlin | 184 | 2026-12-19 | Advisory-locked migrations; debug APKs published | G1 |
| family-assistant | API plus Android | FastAPI, Poetry, ruff and strict mypy, pgvector | 38 | 2026-12-07 | Strongest tooling in the infra group; tests gate publish; digest images | G1 |
| reminders2-app | Web app | FastAPI, uv, React 19, Postgres 18 | 76 | 2026-12-15 | Compose profiles for test and lint; coverage floors | G1 |
| servinga-dashboard | Monitoring dashboard | FastAPI, SQLite, Prometheus | 10 | 2026-07-17 | **Decommissioned**; low value | G1 |
| label-system | Web app plus Android plus print service | FastAPI, React, Kotlin, BLE | 117 | 2026-12-06 | Tests gate build and deploy; SHA tags promoted to `latest` | G1 |
| file-uploader-bot | Telegram bot | python-telegram-bot 21.6, asyncpg, OpenAI | 59 | 2026-12-16 | Validated config dataclasses; unit and integration tests | G2 |
| flight-search-bot | Telegram bot | python-telegram-bot 21.6, psycopg2, pydantic-settings | 9 | 2026-08-24 | No CI tests; allow-list fails open | G2 |
| fuel-weather-bot | Telegram bot | python-telegram-bot 21.6, psycopg2 | 30 | 2026-11-27 | Provider ABC plus aggregator; compat shims left in | G2 |
| verdecora-bot | Telegram bot (notifier) | python-telegram-bot 21.6, aiohttp | 6 | 2026-07-16 | JSON state file; mock-based tests | G2 |
| fitstars | Downloader, FastAPI server, Android TV | FastAPI, SQLite, Playwright, Kotlin | 56 | 2026-12-15 | Best deploy script (SHA tag, health gate, rollback) | G2 |
| Cooking_course | Offline copy plus FastAPI server | FastAPI, Playwright | 20 | 2026-11-07 | Earlier version of fitstars design | G2 |
| asmt_ase1_pdp | Training labs (5 apps) | FastAPI, React 19, nginx gateway | 35 | 2026-12-15 | Tests and deploy in one workflow; nginx fault isolation | G2 |
| budget-site | Web app | FastAPI, SQLAlchemy async, Alembic, React | 54 | 2026-07-16 | Clean layering; secret in frontend build arg | G3 |
| news-site | Web app plus Android | FastAPI, raw asyncpg, React | 60 | 2026-07-17 | Startup DDL; wildcard CORS | G3 |
| poetry-site | Web app | FastAPI, SQLAlchemy, vanilla JS | 10 | 2026-07-17 | Tracked `.env` and `node_modules`; unauthenticated webhook | G3 |
| movie-catalog | Web app plus Telegram bot | FastAPI, aiogram 3.7, MinIO, React | 72 | 2026-09-28 | Only repo with lint in CI; self-audit documents | G3 |
| google-timeline-web-app | Web app | FastAPI, Alembic, React, Google Maps | 25 | 2026-07-24 | Constitution; `--reload` in production image | G3 |
| home-resource-consumption | Web app | FastAPI, structlog, ruff and mypy config, scikit-learn | 38 | 2026-07-17 | ADRs; nginx login rate limit; tracked credentials file | G3 |
| portuguese-expenses | Web app | FastAPI, RS256 JWT, Alembic (14 migrations), React | 85 | 2026-07-19 | Multi-stage build; constitution; tracked `*.py,cover` files | G3 |
| doc-forge | Publishing platform | FastAPI, React, structlog | 71 | 2026-07-29 | Broad ruff set; bandit in CI; deploy not gated | G4 |
| ideal-city-finder | Web app | FastAPI, uv, PostGIS, arq, React | 3 | 2026-09-11 | No CI tests; hard-coded CORS | G4 |
| math-racers | Game web app | FastAPI, Alembic (14), PyJWT, Redis, React | 283 | 2026-12-01 | Strict mypy; Makefile for local CI; non-root image | G4 |
| solfeo-exercises | Web app plus worker | FastAPI, uv, hardened compose, Telegram worker | 212 | 2026-11-15 | **Highest maturity**: CI-gated deploy, STE docs rules, digest pins | G4 |
| family-admin-routine | Admin panel | FastAPI, boto3, docker SDK | 33 | 2026-07-17 | Plaintext env credentials; docker socket | G4 |

## Non-repository items

| Item | What it is | Use for the platform |
|---|---|---|
| `.claude/` | Fourteen `speckit-*` Skills and a `settings.local.json` | Name conflicts to avoid |
| `.specify/`, `specs/` | Spec Kit scaffolding; one spec for a central auth service | Must coexist, never overwritten (D-69) |
| `.code-reviews/`, `code-reviewer.py`, `code-review.sh` | Creative OpenAI-based commit reviewer; key read from `$HOME/.openai_key` | Key-outside-repo pattern |
| `.mcp.json` | One server: `vps-docker` | Source of VPS tool names |
| `local/`, `exportToHTML/` | Personal notes and an HTML export | Not code; ignored |

## Technology summary

- **Language and runtime:** Python 3.12 is the most common version. 3.11, 3.13 and 3.14 also appear.
- **Backends:** FastAPI everywhere; SQLAlchemy 2 async with asyncpg and Alembic in most database apps.
- **Telegram:** python-telegram-bot 21.6 in four bots (polling); aiogram 3.7 in one (FSM, middleware). No webhook.
- **Frontends:** React with Vite (out of scope for version 1, see D-74). Android in four repositories.
- **Deployment:** GHCR images, SSH deploy into one shared Compose stack (`web-folders`) with one nginx, one certbot and one PostgreSQL cluster.
- **Process:** `CONTEXT.md` glossaries, `docs/superpowers/{specs,plans}`, Spec Kit, constitutions, ADRs.

## Limits of this inventory

- Counts of commits and dates come from `git rev-list --count HEAD` and the analysis notes. They were not recomputed after the analysis.
- Some findings were inferred from file names or history and not from file contents. Each evidence file marks "not found" and "not verified" items.
- Runtime behaviour was never observed. For example, the `curl` healthcheck in `family-archive` is reported as "likely failing", not confirmed.
- Tracked secret files (`poetry-site/backend/.env`, `home-resource-consumption/project-administrator/credentials.json`) were identified by path only. Their contents were not opened.
