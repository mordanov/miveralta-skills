# Standards catalog

Counts come from the rule IDs in each standard. M = mandatory (MUST), R = recommended (SHOULD), O = optional (MAY). Hierarchy and override rules: `standards/README.md`.

| Standard | Scope | M | R | O | Owning decisions |
|---|---|---|---|---|---|
| [architecture.md](../standards/architecture.md) | Deployment modes, layout, API contract, health, async | 7 | 6 | 3 | D-05, D-09, D-10, D-15, D-22, D-29, D-30, D-31, D-68, D-69 |
| [python.md](../standards/python.md) | Version, uv, ruff, mypy, settings, logging | 12 | 4 | 4 | D-01-D-04, D-06-D-08, D-10, D-41, D-67 |
| [testing.md](../standards/testing.md) | pytest layout, real PostgreSQL, coverage, migration tests | 7 | 7 | 3 | D-11-D-15, D-21, D-37, D-61 |
| [database.md](../standards/database.md) | PostgreSQL stack, migrations, per-app DB, backup | 11 | 4 | 3 | D-14, D-16-D-23, D-26 |
| [docker.md](../standards/docker.md) | Dockerfile, healthchecks, compose, safe commands | 13 | 3 | 2 | D-21, D-24-D-29 |
| [infrastructure.md](../standards/infrastructure.md) | Modes, nginx, TLS, VPS parameters, rollback, backups | 12 | 5 | 3 | D-20, D-23, D-28, D-30-D-36, D-38 |
| [cicd.md](../standards/cicd.md) | One workflow, gates, image tags, deploy job | 12 | 5 | 3 | D-33, D-36-D-41, D-67 |
| [security.md](../standards/security.md) | Secrets, passwords, JWT, CORS, uploads, exposure | 17 | 5 | 3 | D-06, D-09, D-27, D-34, D-40, D-42-D-49 |
| [internationalization.md](../standards/internationalization.md) | Optional i18n, locale files, key parity | 6 | 5 | 3 | D-09, D-50-D-52, D-74 |
| [telegram-bots.md](../standards/telegram-bots.md) | Bot framework, structure, access, callbacks, state | 10 | 7 | 3 | D-10, D-17, D-53-D-61 |
| [documentation.md](../standards/documentation.md) | Three documents, STE subset, glossary, CLAUDE.md | 10 | 5 | 3 | D-23, D-62-D-69, D-72 |
| **Total** | | **117** | **56** | **33** | |

## Rule index

### ARCH

| ID | Decision | Summary |
|---|---|---|
| ARCH-M01 | D-30 | A project MUST choose its deployment mode first: **shared VPS mode** or **standalone mode**. |
| ARCH-M02 | D-29 | The app repository docker-compose.yml MUST be for local development and standalone mode. |
| ARCH-M03 | D-22 | Every HTTP service MUST expose GET /health/live (no dependencies) and GET /health/ready (checks the database when one is used). |
| ARCH-M04 | D-09 | APIs MUST return stable machine error codes, for example {"error": "USERNAME_TAKEN"}. |
| ARCH-M05 | D-10 | Async handlers MUST NOT run blocking I/O. |
| ARCH-M06 | D-31 | A change for one app MUST NOT edit another app's template, volume or service in a shared infrastructure repository. |
| ARCH-M07 | D-69 | The platform MUST NOT overwrite .specify/ or specs/. |
| ARCH-R01 | D-05 | Services SHOULD use the package app/ with api/, services/, repositories/, models/, plus config.py, logging.py and main.py. |
| ARCH-R02 | D-05 | main.py SHOULD provide a create_app() factory. |
| ARCH-R03 | D-05 | Routers SHOULD contain no business logic. |
| ARCH-R04 | D-05 | Services SHOULD NOT import FastAPI. |
| ARCH-R05 | D-15 | Cross-component APIs SHOULD have a contract test (OpenAPI snapshot or shared JSON contract). |
| ARCH-R06 | D-68 | Architecture decisions SHOULD be recorded in docs/decision-log.md. |
| ARCH-O01 | D-05 | A service under about 500 lines MAY use a flat layout. |
| ARCH-O02 | D-05 | A service MAY use feature packages instead of layers (google-timeline style). |
| ARCH-O03 | D-69 | A project MAY use spec-driven tools (.specify, superpowers plans) next to the platform. |

### PY

| ID | Decision | Summary |
|---|---|---|
| PY-M01 | D-01 | A project MUST use one Python minor version in pyproject.toml, CI and Docker. |
| PY-M02 | D-02 | A project MUST use pyproject.toml (PEP 621) and **uv** with a committed uv.lock. |
| PY-M03 | D-02 | Runtime and dev dependencies MUST be separate ([dependency-groups] dev). |
| PY-M04 | D-03 | **Ruff** MUST be the only linter and formatter. |
| PY-M05 | D-03 | Ruff MUST use line-length = 100 and the rules E,F,W,I,N,UP,B,A,C4,SIM,ASYNC,S,RUF. |
| PY-M06 | D-06 | Configuration MUST be one Settings class (pydantic-settings), cached with lru_cache. |
| PY-M07 | D-06 | Secrets MUST be SecretStr with no default. |
| PY-M08 | D-06 | Code MUST NOT read os.environ outside config.py. |
| PY-M09 | D-06 | .env.example MUST list every variable name with comments. |
| PY-M10 | D-07 | App code MUST use plain variable names. |
| PY-M11 | D-08 | Logs MUST go to stdout, take the level from LOG_LEVEL, and MUST NOT contain secrets. |
| PY-M12 | D-10 | Async code MUST NOT block the event loop. |
| PY-R01 | D-04 | Projects SHOULD run **mypy strict** with the pydantic plugin in CI. |
| PY-R02 | D-08 | Logs SHOULD be JSON lines with a request_id from a ContextVar (reuse X-Request-ID from nginx) and redaction of keys matching password/sec... |
| PY-R03 | D-41 | pre-commit SHOULD mirror CI (ruff, ruff-format, mypy, secret scan). |
| PY-R04 | D-67 | Commits SHOULD follow Conventional Commits. |
| PY-O01 | D-08 | A project MAY use structlog instead of stdlib logging. |
| PY-O02 | D-02 | An existing project MAY keep exact-pinned requirements.txt plus requirements-dev.txt, or Poetry. |
| PY-O03 | D-04 | I/O adapters MAY use a documented relaxed mypy mode. |
| PY-O04 | D-05 | A tiny script under about 500 lines MAY use a flat layout. |

### TEST

| ID | Decision | Summary |
|---|---|---|
| TEST-M01 | D-11 | pytest config MUST be in pyproject.toml with asyncio_mode = "auto", testpaths = ["tests"] and markers unit and integration. |
| TEST-M02 | D-11 | Tests MUST live in tests/unit/ and tests/integration/. |
| TEST-M03 | D-11 | CI MUST run both unit and integration tests. |
| TEST-M04 | D-12 | An app that uses PostgreSQL MUST test against real PostgreSQL (CI service container or testcontainers) at the same major version as produ... |
| TEST-M05 | D-12 | A database fixture MUST refuse database names that do not end in _test. |
| TEST-M06 | D-12 | Tests MUST mock only external systems (HTTP APIs, Telegram, OpenAI, S3). |
| TEST-M07 | D-37 | Tests MUST pass before deploy. |
| TEST-R01 | D-13 | CI SHOULD report coverage (--cov, term-missing). |
| TEST-R02 | D-13 | A project that sets a coverage gate SHOULD record the number and the reason in its CLAUDE.md. |
| TEST-R03 | D-13 | Tests SHOULD cover first: critical business logic, permission boundaries, migrations, and external-integration boundaries. |
| TEST-R04 | D-14 | CI SHOULD run alembic upgrade head on an empty database, alembic check (model drift) and a heads check. |
| TEST-R05 | D-15 | Cross-component APIs SHOULD have contract tests (OpenAPI snapshot or shared JSON contract). |
| TEST-R06 | D-21 | The PostgreSQL major version in CI SHOULD equal production. |
| TEST-R07 | D-61 | Bot tests SHOULD call handlers directly with AsyncMock objects and never touch the network. |
| TEST-O01 | D-13 | A project MAY set a numeric coverage gate (if it follows TEST-R02). |
| TEST-O02 | D-12 | A project MAY use testcontainers instead of a CI service container. |
| TEST-O03 | D-15 | Single-component apps MAY skip contract tests. |

### DB

| ID | Decision | Summary |
|---|---|---|
| DB-M01 | D-17 | An app that uses PostgreSQL MUST use SQLAlchemy 2.x async (Mapped[] typed models), asyncpg and Alembic. |
| DB-M02 | D-17 | Production code MUST NOT call create_all, run startup DDL, or run ALTER TABLE ... |
| DB-M03 | D-18 | Migration files MUST be named NNNN_short_description.py (sequential, zero padded). |
| DB-M04 | D-18 | Data seeding MUST be explicit and idempotent. |
| DB-M05 | D-19 | Migrations MUST NOT run inside the application CMD. |
| DB-M06 | D-20 | Each app MUST have its own database <app> (snake case) and role <app>_user on a shared cluster. |
| DB-M07 | D-20 | The app role MUST NOT be a superuser and MUST NOT have CREATEDB. |
| DB-M08 | D-22 | GET /health/ready MUST check the database. |
| DB-M09 | D-23 | An app that holds data MUST have a documented backup and restore procedure (pg_dump -Fc and pg_restore) in docs/deployment-administration... |
| DB-M10 | D-23 | The restore MUST be tested at least once, and the date recorded in the administration guide. |
| DB-M11 | D-26 | Production compose MUST NOT publish the database port. |
| DB-R01 | D-21 | Local compose and CI SHOULD use the same PostgreSQL major version as production (currently 18.x in web-folders), with a pinned image tag. |
| DB-R02 | D-23 | A scheduled backup job SHOULD exist. |
| DB-R03 | D-14 | CI SHOULD run alembic upgrade head, alembic check and a heads check. |
| DB-R04 | D-18 | A migration SHOULD be reviewed for lock time before it runs on a large table. |
| DB-O01 | D-16 | An app without persistent relational data MAY have no database. |
| DB-O02 | D-17 | An existing app MAY keep psycopg3 sync (solfeo-exercises style) until it is rewritten. |
| DB-O03 | D-16 | A small app MAY use SQLite or JSON state when it has no PostgreSQL requirement (fitstars, verdecora-bot, asmt_ase1_pdp). |

### DOCKER

| ID | Decision | Summary |
|---|---|---|
| DOCKER-M01 | D-24 | The Dockerfile MUST be multi-stage. |
| DOCKER-M02 | D-24 | The final image MUST run as a non-root numeric user (uid 10001) set with USER. |
| DOCKER-M03 | D-24 | The base image tag MUST be pinned (for example python:3.12-slim). |
| DOCKER-M04 | D-24 | CMD MUST use exec form. |
| DOCKER-M05 | D-24 | The image MUST NOT take secrets as build args. |
| DOCKER-M06 | D-24 | .dockerignore MUST be an allow-list (exclude all, then include what the build needs). |
| DOCKER-M07 | D-25 | Every long-running service MUST have a HEALTHCHECK or compose healthcheck that does not need curl. |
| DOCKER-M08 | D-26 | Compose files MUST NOT have a version: key. |
| DOCKER-M09 | D-26 | Secrets in compose MUST use ${VAR:?message}. |
| DOCKER-M10 | D-26 | Services behind a proxy MUST use expose, not ports. |
| DOCKER-M11 | D-26 | Services MUST have log rotation (json-file with max-size and max-file). |
| DOCKER-M12 | D-28 | Deploy and maintenance scripts MUST NOT run docker compose down -v, docker volume prune or docker system prune --volumes. |
| DOCKER-M13 | D-29 | Compose file roles follow ARCH-M02: dev compose in the app repo, shared-VPS files in deploy/web-folders/. |
| DOCKER-R01 | D-27 | Production services SHOULD use read_only: true with tmpfs for writable paths, cap_drop: [ALL], security_opt: [no-new-privileges:true] and... |
| DOCKER-R02 | D-21 | The PostgreSQL image tag SHOULD be pinned and match production. |
| DOCKER-R03 | D-24 | Build SHOULD install from the lock with uv sync --frozen --no-dev. |
| DOCKER-O01 | D-24 | A project MAY pin the base image by digest (solfeo-exercises). |
| DOCKER-O02 | D-27 | An app that needs a writable root file system MAY skip read_only and SHOULD document why. |

### INFRA

| ID | Decision | Summary |
|---|---|---|
| INFRA-M01 | D-30 | A project MUST run in one of two modes. |
| INFRA-M02 | D-31 | Changes to shared infrastructure (nginx templates, sites.yaml, shared compose) MUST add new files or new entries for the new app only. |
| INFRA-M03 | D-32 | Shared VPS parameters MUST be kept in one place: config/infrastructure.yaml (a copy of config/infrastructure.example.yaml). |
| INFRA-M04 | D-33 | A public app MUST get a sites.yaml entry and three nginx templates in the infra repo: <id>-http, <id>-http-redirect, <id>-https. |
| INFRA-M05 | D-33 | Upstreams MUST use dynamic resolution (resolver 127.0.0.11 plus set $upstream). |
| INFRA-M06 | D-33 | nginx -t MUST run before every reload. |
| INFRA-M07 | D-35 | TLS MUST use Let's Encrypt with certbot webroot, TLS 1.2 and 1.3 only, and automatic renewal. |
| INFRA-M08 | D-36 | Deploy secrets MUST use these GitHub names: VPS_HOST, VPS_USER, VPS_PORT (default 22), VPS_SSH_KEY, VPS_KNOWN_HOSTS, VPS_WEB_FOLDERS_DIR. |
| INFRA-M09 | D-28 | Deploys MUST start only the target app services (up -d --no-deps <svc>). |
| INFRA-M10 | D-38 | A deploy MUST record the previous image tag so that rollback is possible. |
| INFRA-M11 | D-20 | The infra repo MUST create each app's database and role idempotently. |
| INFRA-M12 | D-23 | Every app with data MUST have a backup and restore procedure. |
| INFRA-R01 | D-34 | Every HTTPS site SHOULD send Strict-Transport-Security, X-Content-Type-Options: nosniff, X-Frame-Options: DENY (or CSP frame-ancestors) a... |
| INFRA-R02 | D-34 | Login endpoints SHOULD have a limit_req rate limit. |
| INFRA-R03 | D-34 | Each site SHOULD set its own client_max_body_size, not the global 500M. |
| INFRA-R04 | D-23 | A scheduled backup job SHOULD run on the VPS. |
| INFRA-R05 | D-38 | After deploy, the pipeline SHOULD check health and roll back on failure. |
| INFRA-O01 | D-33 | An internal app MAY have no nginx entry (nginx is optional). |
| INFRA-O02 | D-34 | WebSocket headers (Upgrade, Connection) MAY be set for sites that need them. |
| INFRA-O03 | D-30 | Standalone mode MAY use its own reverse proxy. |

### CICD

| ID | Decision | Summary |
|---|---|---|
| CICD-M01 | D-37 | A repository MUST have one workflow ci-cd.yml with the jobs quality (ruff, format check, mypy when enabled), test (unit and integration,... |
| CICD-M02 | D-37 | deploy MUST run only on main and MUST have needs: [quality, test, build]. |
| CICD-M03 | D-37 | Pull requests MUST run quality, test and a non-pushing build. |
| CICD-M04 | D-38 | Images MUST be tagged sha-<full commit sha>. |
| CICD-M05 | D-38 | The deploy MUST record the previous tag for rollback. |
| CICD-M06 | D-39 | The deploy job MUST write the SSH key from a secret into a temp dir (umask 077) and remove it in an always() step. |
| CICD-M07 | D-39 | The deploy job MUST pin the host key (VPS_KNOWN_HOSTS, StrictHostKeyChecking=yes). |
| CICD-M08 | D-39 | The deploy job MUST set concurrency with cancel-in-progress: false, timeout-minutes and least-privilege permissions. |
| CICD-M09 | D-39 | The remote script MUST use flock, validate the sha format, pull, start only the app services with up -d --no-deps, check health, and roll... |
| CICD-M10 | D-39 | Secrets MUST NOT appear in run: command text (no echo '${{ secrets.X }}' inside an SSH command). |
| CICD-M11 | D-36 | The deploy job MUST use environment: production and the secret names in INFRA-M08. |
| CICD-M12 | D-33 | The workflow MUST NOT hide a failed nginx -t. |
| CICD-R01 | D-40 | CI SHOULD run a dependency audit (pip-audit or a uv-based audit). |
| CICD-R02 | D-40 | CI or pre-commit SHOULD run secret scanning (gitleaks). |
| CICD-R03 | D-41 | pre-commit SHOULD mirror CI checks. |
| CICD-R04 | D-67 | Branch protection SHOULD require the CI check on main. |
| CICD-R05 | D-38 | Action versions SHOULD be pinned to a major version or a commit sha. |
| CICD-O01 | D-38 | A latest alias MAY be pushed for compatibility. |
| CICD-O02 | D-38 | An image digest MAY be recorded next to the tag (family-assistant). |
| CICD-O03 | D-37 | A project with a second deliverable (mobile app, TV package) MAY add extra publish workflows (solfeo-exercises, fitstars). |

### SEC

| ID | Decision | Summary |
|---|---|---|
| SEC-M01 | D-42 | No secret value MUST be committed. |
| SEC-M02 | D-42 | A leaked secret MUST be rotated. |
| SEC-M03 | D-43 | Production secrets MUST live in the VPS .env (mode 0600, owner deploy) or in GitHub Secrets. |
| SEC-M04 | D-43 | No secret MUST pass through VITE_* variables or Docker build args. |
| SEC-M05 | D-44 | Passwords MUST use argon2id (preferred) or bcrypt. |
| SEC-M06 | D-44 | Secret comparison MUST use secrets.compare_digest. |
| SEC-M07 | D-44 | There MUST be no default users or default passwords. |
| SEC-M08 | D-45 | JWT MUST use **PyJWT**. |
| SEC-M09 | D-45 | When a browser client exists, tokens MUST go in HttpOnly, Secure, SameSite=Lax cookies. |
| SEC-M10 | D-46 | CORS MUST use an explicit origin list from settings. |
| SEC-M11 | D-47 | Uploads MUST apply a size limit first, then a magic-byte MIME check, generated file names, storage outside the web root, and serving thro... |
| SEC-M12 | D-47 | Outbound fetches of user-given URLs MUST use an allow-list and https only. |
| SEC-M13 | D-47 | Webhooks MUST verify a signature or shared secret. |
| SEC-M14 | D-49 | Containers MUST NOT mount /var/run/docker.sock unless a maintenance service needs it and the reason is documented. |
| SEC-M15 | D-49 | Management UIs (for example pgweb) and database ports MUST NOT be published in production compose. |
| SEC-M16 | D-06 | Production MUST refuse weak or missing secrets at startup. |
| SEC-M17 | D-09 | Error responses MUST NOT leak internal details. |
| SEC-R01 | D-48 | Login and expensive endpoints SHOULD be rate-limited in nginx and in the app. |
| SEC-R02 | D-40 | Secret scanning (gitleaks) SHOULD run in pre-commit or CI. |
| SEC-R03 | D-45 | Multi-service JWT SHOULD use RS256 with PEM keys from env. |
| SEC-R04 | D-34 | HTTPS sites SHOULD send security headers. |
| SEC-R05 | D-27 | Production containers SHOULD be hardened. |
| SEC-O01 | D-44 | An existing project MAY keep bcrypt hashes. |
| SEC-O02 | D-45 | A single-service app MAY use HS256 instead of RS256 (with a long secret). |
| SEC-O03 | D-47 | Assumption: virus scanning of uploads MAY be added. |

### I18N

| ID | Decision | Summary |
|---|---|---|
| I18N-M01 | D-50 | User-facing strings MUST NOT be hard-coded. |
| I18N-M02 | D-50 | The default language MUST be en. |
| I18N-M03 | D-51 | Web frontends MUST use react-i18next with locale files locales/<lang>.json. |
| I18N-M04 | D-51 | A test MUST fail when keys differ between languages (key-parity test). |
| I18N-M05 | D-09 | Backends MUST return error codes and MUST NOT return translated text. |
| I18N-M06 | D-51 | Python-side text (bots, emails) MUST use locales/<lang>.json with a helper t(key, lang, **params). |
| I18N-R01 | D-52 | Keys SHOULD be dotted, lowercase and grouped by feature: feature.screen.element. |
| I18N-R02 | D-52 | Plurals SHOULD use library plural suffixes (_one, _other). |
| I18N-R03 | D-52 | Dates, numbers and currency SHOULD use locale-aware formatting (Intl in JavaScript, babel in Python). |
| I18N-R04 | D-52 | The user language SHOULD be stored in the database. |
| I18N-R05 | D-52 | A project SHOULD keep a checklist for adding a language (solfeo-exercises style). |
| I18N-O01 | D-50 | A project MAY skip i18n completely. |
| I18N-O02 | D-51 | A bot MAY use a small dictionary helper instead of a library (flight-search-bot, fuel-weather-bot style). |
| I18N-O03 | D-50 | A project MAY ship one language only and still use locale files to allow later growth. |

### TG

| ID | Decision | Summary |
|---|---|---|
| TG-M01 | D-55 | A bot MUST use the package app/ with main.py (wiring only), config.py, handlers/<feature>.py (each exposing register(application)), servi... |
| TG-M02 | D-55 | A bot MUST register its command list with set_my_commands in post_init. |
| TG-M03 | D-56 | A bot MUST register a global error handler (add_error_handler) that logs with context and sends a generic message. |
| TG-M04 | D-57 | Access control MUST fail closed: an empty allow-list means deny all. |
| TG-M05 | D-58 | callback_data MUST use the form <prefix>:<value>, at most 64 bytes. |
| TG-M06 | D-60 | The token variable MUST be TELEGRAM_BOT_TOKEN (in shared infra: <APP>_TELEGRAM_BOT_TOKEN). |
| TG-M07 | D-60 | Only one polling process MUST run per token. |
| TG-M08 | D-60 | Health MUST use a heartbeat file written by a repeating job. |
| TG-M09 | D-10 | Handlers MUST NOT run blocking I/O. |
| TG-M10 | D-17 | A bot with a database MUST use Alembic. |
| TG-R01 | D-53 | The default framework SHOULD be python-telegram-bot, pinned to a minor version (currently 21.6), in polling mode. |
| TG-R02 | D-59 | State SHOULD live in the database or a volume file, never only in memory. |
| TG-R03 | D-59 | Bots SHOULD prefer command arguments and inline buttons over multi-step dialogs. |
| TG-R04 | D-59 | Schedules SHOULD use JobQueue. |
| TG-R05 | D-59 | State files SHOULD be written atomically (write a temp file, then os.replace). |
| TG-R06 | D-61 | Bot tests SHOULD mock Update and Bot with AsyncMock, never call the network, and test handlers directly. |
| TG-R07 | D-61 | Bulk sends SHOULD use PTB AIORateLimiter. |
| TG-O01 | D-53 | A bot with finite-state dialogs and middleware MAY use **aiogram 3** (movie-catalog uses FSM and WhitelistMiddleware). |
| TG-O02 | D-54 | Webhook mode MAY be used. |
| TG-O03 | D-59 | A bot MAY keep small state in a JSON file on a volume when it has no database. |

### DOC

| ID | Decision | Summary |
|---|---|---|
| DOC-M01 | D-62 | Each applicable application MUST have exactly three documents: docs/user-guide.md, docs/deployment-administration-guide.md and docs/contr... |
| DOC-M02 | D-62 | The project MUST keep a documentation ownership matrix. |
| DOC-M03 | D-62 | A document MUST link to the owner of a topic. |
| DOC-M04 | D-63 | The three documents MUST use Simplified Technical English (STE) rules as enforced by scripts/validate-docs.sh: a procedure sentence has a... |
| DOC-M05 | D-63 | The documents MUST use only terms from docs/glossary.md. |
| DOC-M06 | D-64 | The platform MUST NOT claim ASD-STE100 compliance. |
| DOC-M07 | D-66 | Each project MUST have a CLAUDE.md with: purpose, stack, the real run, test, lint and migrate commands, structure, hard rules, and links... |
| DOC-M08 | D-66 | CLAUDE.md MUST include the four behavior rules: think before coding, simplicity first, surgical changes, goal-driven execution. |
| DOC-M09 | D-72 | A recorded exception to a mandatory rule MUST be written in docs/decision-log.md. |
| DOC-M10 | D-23 | The administration guide MUST hold the backup and restore procedure. |
| DOC-R01 | D-65 | A project SHOULD keep a glossary docs/glossary.md with approved terms and an _Avoid_: column. |
| DOC-R02 | D-65 | A project with many domain terms SHOULD keep a CONTEXT.md domain glossary. |
| DOC-R03 | D-68 | Decisions SHOULD be recorded in docs/decision-log.md (date, decision, reason). |
| DOC-R04 | D-67 | Documentation changes SHOULD use Conventional Commits (docs: ...). |
| DOC-R05 | D-63 | scripts/validate-docs.sh SHOULD run in CI and in pre-commit. |
| DOC-O01 | D-68 | Larger decisions MAY use ADRs (home-resource-consumption style). |
| DOC-O02 | D-62 | A project MAY split user and developer docs into folders (docs/user/, docs/developer/) as solfeo-exercises does, if the three owner docum... |
| DOC-O03 | D-69 | A project MAY keep specs/ and .specify/ next to the documents. |
