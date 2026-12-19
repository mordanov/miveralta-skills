# Cross-repository analysis

Input: 26 repositories (`research/repository-inventory.md`). Raw notes: `research/evidence/`. Decisions derived from this analysis: `research/decisions-and-rationale.md` (IDs `D-xx`).

Classes: **COMMON** used consistently in several repositories. **RECOMMENDED** useful practice found in one or more repositories that becomes a standard. **PROJECT-SPECIFIC** relevant to one application. **CONFLICTING** different implementations, decision required. **ANTI-PATTERN** must not be repeated.

Wording: "most", "many" and "several" are qualitative. Evidence notes did not count every repository for every item.

## 1. Python and tooling

| Practice | Class | Where | Decision |
|---|---|---|---|
| FastAPI backends | COMMON | Nearly all web apps | D-05 |
| Python 3.12 | COMMON | budget-site, solfeo-exercises, math-racers, all Telegram bots | D-01 |
| Different Python versions in CI and Docker | ANTI-PATTERN | family-kitchen-recipes, poetry-site, doc-forge | D-01 |
| `pyproject.toml` plus `uv.lock` | RECOMMENDED | ideal-city-finder, solfeo-exercises, reminders2-app | D-02 |
| Exact-pinned `requirements.txt` | COMMON | budget-site, news-site, bots, asmt_ase1_pdp | D-02 (accepted for existing) |
| Poetry | PROJECT-SPECIFIC | family-assistant | D-02 |
| `>=` ranges, no lock | ANTI-PATTERN | doc-forge, home-resource-consumption, math-racers (runtime) | D-02 |
| Test packages in the runtime requirements file | ANTI-PATTERN | flight-search-bot, news-site, servinga-dashboard | D-02 |
| Ruff configured with line length 100 | RECOMMENDED | doc-forge, math-racers, home-resource-consumption, family-assistant, reminders2-app | D-03 |
| Ruff in CI | RECOMMENDED | movie-catalog, family-assistant, reminders2-app, solfeo-exercises, doc-forge | D-03 |
| Ruff configured but not run in CI | ANTI-PATTERN | home-resource-consumption, family-archive (pinned only) | D-03 |
| Black plus isort plus flake8 | CONFLICTING | portuguese-expenses, math-racers (Black with ruff) | D-03 (ruff only) |
| No lint or type tooling | ANTI-PATTERN | Most small repos and all five Telegram bots outside movie-catalog | D-03, D-04 |
| mypy strict with pydantic plugin | RECOMMENDED | math-racers, solfeo-exercises, family-assistant, reminders2-app | D-04 |
| Layered `api → services → repositories` | COMMON | budget-site, portuguese-expenses, solfeo-exercises, family-assistant | D-05 |
| Feature packages | CONFLICTING | google-timeline-web-app | D-05 (allowed alternative) |
| pydantic-settings `Settings` | COMMON | Most repos | D-06 |
| Secrets with no default, fail closed | RECOMMENDED | portuguese-expenses, google-timeline, family-assistant | D-06 |
| Insecure default secrets in code | ANTI-PATTERN | budget-site, news-site, family-kitchen-recipes, movie-catalog | D-06 |
| Per-app env var prefix in shared `.env` | COMMON | family-archive, news-site, fitstars, family-assistant | D-07 |
| JSON logs with request id | RECOMMENDED | family-assistant, math-racers, home-resource-consumption, solfeo-exercises | D-08 |
| Plain `logging.basicConfig` | COMMON | Most repos | D-08 (accepted minimum) |
| No logging configuration | ANTI-PATTERN | label-system, servinga-dashboard, doc-forge server pieces | D-08 |
| Error codes instead of translated text | RECOMMENDED | solfeo-exercises | D-09 |
| Translated text from the backend | CONFLICTING | ideal-city-finder | D-09 |
| Exception text sent to chat users | ANTI-PATTERN | file-uploader-bot | D-09 |
| Sync I/O in async handlers | ANTI-PATTERN | flight-search-bot, poetry-site | D-10 |

## 2. Testing

| Practice | Class | Where | Decision |
|---|---|---|---|
| `asyncio_mode = "auto"` | COMMON | All Python repos with tests | D-11 |
| `unit` and `integration` markers, separate CI stages | RECOMMENDED | math-racers, file-uploader-bot | D-11 |
| Real PostgreSQL in tests | RECOMMENDED | solfeo-exercises, family-assistant, reminders2-app, family-archive (testcontainers) | D-12 |
| SQLite instead of production PostgreSQL | ANTI-PATTERN | budget-site, family-kitchen-recipes, portuguese-expenses | D-12 |
| Test database name guard | RECOMMENDED | solfeo-exercises | D-12 |
| Numeric coverage gate | CONFLICTING | 70 % (reminders2-app), 80 % (doc-forge, portuguese-expenses), 85 % (home-resource-consumption) | D-13 (no mandatory number) |
| Coverage-chasing test files | ANTI-PATTERN | portuguese-expenses | D-13 |
| Migration checks in CI | RECOMMENDED | solfeo-exercises, home-resource-consumption | D-14 |
| Contract tests | RECOMMENDED | family-assistant, fitstars | D-15 |
| Tests exist but never run in CI | ANTI-PATTERN | flight-search-bot, fuel-weather-bot, google-timeline-web-app, ideal-city-finder | D-37 |
| Bot tests with mocked Telegram objects | RECOMMENDED | verdecora-bot, file-uploader-bot | D-61 |

## 3. Database

| Practice | Class | Where | Decision |
|---|---|---|---|
| SQLAlchemy 2 async plus asyncpg plus Alembic | COMMON | budget-site, math-racers, google-timeline, portuguese-expenses, family-assistant | D-17 |
| Startup DDL, `create_all` | ANTI-PATTERN | news-site, poetry-site, flight-search-bot, file-uploader-bot, fuel-weather-bot | D-17 |
| Sequential migration names `NNNN_…` | RECOMMENDED | math-racers, solfeo-exercises, portuguese-expenses | D-18 |
| Random-hash or date-prefixed names | CONFLICTING | ideal-city-finder, reminders2-app | D-18 |
| `alembic upgrade head && uvicorn` in CMD | ANTI-PATTERN | family-kitchen-recipes, label-system, movie-catalog, google-timeline | D-19 |
| One-shot migrate service | RECOMMENDED | family-assistant | D-19 |
| Advisory lock around migrations | RECOMMENDED | family-archive | D-19 |
| One database and role per app on a shared cluster | COMMON | web-folders | D-20 |
| Seeding default users at every start | ANTI-PATTERN | budget-site, home-resource-consumption, google-timeline, family-kitchen-recipes | D-44 |
| Seeding users in a migration | RECOMMENDED (with limits) | portuguese-expenses | D-18 |
| Static `/health` that checks nothing | ANTI-PATTERN | budget-site, movie-catalog | D-22 |
| Liveness and readiness endpoints | RECOMMENDED | family-assistant | D-22 |
| No scheduled backups | ANTI-PATTERN (platform gap) | web-folders | D-23 |
| PostgreSQL version drift between CI and production | CONFLICTING | family-assistant (16), reminders2-app (18), production (18.7) | D-21 |

## 4. Docker and Compose

| Practice | Class | Where | Decision |
|---|---|---|---|
| Root container user | ANTI-PATTERN | Most repos | D-24 |
| Non-root numeric user | RECOMMENDED | family-assistant, math-racers, solfeo-exercises | D-24 |
| Multi-stage build | RECOMMENDED | family-assistant, math-racers, portuguese-expenses, asmt_ase1_pdp | D-24 |
| Compiler left in final image | ANTI-PATTERN | budget-site, news-site, movie-catalog, family-archive | D-24 |
| Digest-pinned base images | RECOMMENDED | solfeo-exercises, web-folders (Postgres) | D-24 (optional digest) |
| Explicit COPY file lists | ANTI-PATTERN | file-uploader-bot, fuel-weather-bot (caused broken images) | D-24 |
| `--reload` in a production image | ANTI-PATTERN | google-timeline-web-app | D-24 |
| Healthcheck without `curl` | RECOMMENDED | family-assistant | D-25 |
| Healthcheck using a tool the image lacks | ANTI-PATTERN | family-archive | D-25 |
| Most services without healthcheck | ANTI-PATTERN | web-folders (5 of about 55), most single repos | D-25 |
| `${VAR:?}` required variables | RECOMMENDED | movie-catalog, reminders2-app, solfeo-exercises | D-26 |
| `change-me-*` defaults in compose | ANTI-PATTERN | web-folders, budget-site, poetry-site | D-26 |
| Obsolete `version:` key | ANTI-PATTERN | news-site, movie-catalog, label-system | D-26 |
| Published database port | ANTI-PATTERN | label-system, ideal-city-finder, google-timeline | D-26, D-49 |
| Hardened service (read-only root, `cap_drop`) | RECOMMENDED | solfeo-exercises | D-27 |
| `docker.sock` mount | ANTI-PATTERN (justified once) | family-admin-routine, web-folders cleanup service | D-49 |
| Two deployment models in one repo | CONFLICTING | movie-catalog, budget-site | D-29 |

## 5. Infrastructure and deployment

| Practice | Class | Where | Decision |
|---|---|---|---|
| App repo builds an image, infra repo runs it | COMMON | Most app repos and web-folders | D-30 |
| Manifest-driven nginx sites (`sites.yaml`) | RECOMMENDED | web-folders | D-33 |
| Dynamic upstream resolution | RECOMMENDED | web-folders, asmt_ase1_pdp, movie-catalog | D-33 |
| HTTP first, HTTPS after certificate exists | RECOMMENDED | web-folders (`start.sh`) | D-35 |
| `nginx -t \|\| true` | ANTI-PATTERN | web-folders deploy | D-33 |
| Security headers and rate limit in nginx | RECOMMENDED | solfeo-exercises, math-racers, home-resource-consumption | D-34 |
| No headers or rate limit in shared templates | ANTI-PATTERN (platform gap) | web-folders | D-34 |
| Three VPS path conventions | CONFLICTING | app repos, label-system, web-folders | D-32 |
| Manual first certificate issuance | PROJECT-SPECIFIC | web-folders | D-35 |
| Shared Postgres provisioning script | RECOMMENDED | web-folders (`deploy-one-db.sh`) | D-20 |
| Config-only rollback (`git reset`) | PROJECT-SPECIFIC | web-folders | D-38, D-39 (image rollback added) |

## 6. CI/CD

| Practice | Class | Where | Decision |
|---|---|---|---|
| Identical `build-deploy.yml` copied across repos | COMMON | Most app repos | D-37 (replaced by gated workflow) |
| Deploy not gated on tests | ANTI-PATTERN | Most app repos | D-37 |
| Tests and deploy in one workflow with `needs` | RECOMMENDED | asmt_ase1_pdp, fitstars, label-system | D-37 |
| Tests via `workflow_call` before publish | RECOMMENDED | family-assistant | D-37 |
| `:latest` only | ANTI-PATTERN | Most app repos, 43 places in web-folders compose | D-38 |
| SHA tags with `latest` promotion | RECOMMENDED | label-system, fitstars | D-38 |
| `ssh-keyscan` every run | ANTI-PATTERN | Most app repos, web-folders | D-39 |
| Pinned `VPS_KNOWN_HOSTS` | RECOMMENDED | fitstars, solfeo-exercises | D-39 |
| `cancel-in-progress: true` on deploy | ANTI-PATTERN | Most app repos | D-39 |
| `flock`, health gate, automatic rollback | RECOMMENDED | fitstars, solfeo-exercises | D-39 |
| GitHub environment `production` | RECOMMENDED | fitstars (only) | D-36 |
| Secret echoed in an SSH command | ANTI-PATTERN | portuguese-expenses | D-39 |
| Dependency audit | RECOMMENDED | solfeo-exercises | D-40 |
| Pre-commit mirrors CI | RECOMMENDED | solfeo-exercises, reminders2-app | D-41 |
| Compose validated in CI with dummy values | RECOMMENDED | movie-catalog, web-folders, reminders2-app | D-37 |
| Debug-signed APK served from production | ANTI-PATTERN | family-archive | out of scope (Android) |

## 7. Security

| Practice | Class | Where | Decision |
|---|---|---|---|
| Secret files tracked in git | ANTI-PATTERN | poetry-site (`backend/.env`), home-resource-consumption (`credentials.json`) | D-42 |
| Secret passed as `VITE_*` build arg | ANTI-PATTERN | budget-site | D-43 |
| Argon2 password hashing | RECOMMENDED | family-archive, family-assistant | D-44 |
| bcrypt | COMMON | Most repos | D-44 (accepted) |
| Plaintext password comparison | ANTI-PATTERN | family-admin-routine | D-44 |
| Constant-time secret comparison | RECOMMENDED | family-kitchen-recipes, fitstars, family-assistant | D-44 |
| python-jose | CONFLICTING | Many repos | D-45 (PyJWT) |
| PyJWT, RS256 with env PEM keys | RECOMMENDED | portuguese-expenses, math-racers | D-45 |
| `HttpOnly` cookie, `Secure` flag | RECOMMENDED | movie-catalog, fitstars | D-45 |
| Cookie without `Secure` | ANTI-PATTERN | Cooking_course (fixed in fitstars) | D-45 |
| Token in `localStorage` | ANTI-PATTERN | budget-site, google-timeline | D-45 |
| Wildcard CORS with credentials | ANTI-PATTERN | news-site, poetry-site, family-kitchen-recipes, label-system | D-46 |
| Magic-byte upload check | RECOMMENDED | portuguese-expenses, solfeo-exercises | D-47 |
| Public `/uploads` | ANTI-PATTERN | budget-site, portuguese-expenses | D-47 |
| Unauthenticated webhook | ANTI-PATTERN | poetry-site | D-47 |
| SSRF-aware allow-list | RECOMMENDED | asmt_ase1_pdp | D-47 |
| Rate limiting | RECOMMENDED | home-resource-consumption, family-archive, family-assistant | D-48 |
| Bot allow-list fails open | ANTI-PATTERN | flight-search-bot | D-57 |
| Documented restriction missing in code | ANTI-PATTERN | file-uploader-bot | D-57 |
| Homegrown pre-commit secret scan | RECOMMENDED | math-racers | D-40 |
| Hardening script (UFW, fail2ban, unattended upgrades) | RECOMMENDED | web-folders (`security-setup.sh`) | D-35 (infra standard) |

## 8. Internationalization

| Practice | Class | Where | Decision |
|---|---|---|---|
| react-i18next with key-parity test | RECOMMENDED | solfeo-exercises, family-archive | D-51 |
| Hand-rolled dictionaries | CONFLICTING | budget-site, google-timeline, poetry-site | D-51 |
| Dictionary helper `t(key, lang)` in bots | COMMON | flight-search-bot, fuel-weather-bot | D-51 |
| Hard-coded Russian UI | PROJECT-SPECIFIC | news-site, family-kitchen-recipes | D-50 |
| Per-user language stored in database | COMMON | file-uploader-bot, flight-search-bot, fuel-weather-bot | D-52 |
| Pluralization, currency, locale formatting | not found | no repo | D-52 (recommendation without precedent) |

## 9. Telegram bots

| Practice | Class | Where | Decision |
|---|---|---|---|
| python-telegram-bot 21.6, polling | COMMON | Four bots | D-53 |
| aiogram 3 with FSM and middleware | CONFLICTING | movie-catalog | D-53 (alternative) |
| Webhook | not found | no repo | D-54 (assumption) |
| One large `bot.py` | ANTI-PATTERN | flight-search-bot, file-uploader-bot | D-55 |
| `handlers/` package plus thin wiring | RECOMMENDED | fuel-weather-bot | D-55 |
| `set_my_commands` at startup | RECOMMENDED | fuel-weather-bot, file-uploader-bot | D-55 |
| Global error handler | not found | no bot | D-56 |
| `callback_data` `prefix:value` | COMMON | file-uploader-bot, fuel-weather-bot | D-58 |
| `callback_data` `prefix_value` | CONFLICTING | flight-search-bot | D-58 |
| No FSM, command arguments and DB state | COMMON | All PTB bots | D-59 |
| Hand-rolled sleep loop instead of JobQueue | CONFLICTING | verdecora-bot | D-59 |
| Non-atomic JSON state write | ANTI-PATTERN | verdecora-bot | D-59 |
| Three token variable names | CONFLICTING | `BOT_TOKEN`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_TOKEN` | D-60 |
| Provider ABC plus aggregator | RECOMMENDED | fuel-weather-bot | D-55 (optional pattern) |
| Telegram API retry and rate limiting | not found | no bot | D-61 (recommendation without precedent) |
| Backward-compat shims left in place | ANTI-PATTERN | fuel-weather-bot | D-55 |

## 10. Documentation and process

| Practice | Class | Where | Decision |
|---|---|---|---|
| STE-style docs rules with sentence-length tests | RECOMMENDED | solfeo-exercises | D-63 |
| `CONTEXT.md` glossary with `_Avoid_` | RECOMMENDED | family-archive, family-assistant, fitstars, solfeo-exercises | D-65 |
| Decision log or ADRs | RECOMMENDED | solfeo-exercises, home-resource-consumption | D-68 |
| Constitution with MUST and rationale | RECOMMENDED | doc-forge, math-racers, portuguese-expenses, google-timeline | D-72 (hierarchy) |
| `CLAUDE.md` with behaviour rules only | COMMON | doc-forge, math-racers, fuel-weather-bot, google-timeline | D-66 |
| `CLAUDE.md` with real run and test commands | not found | no repo | D-66 |
| Stale README or deploy docs | ANTI-PATTERN | news-site, fitstars, family-assistant, web-folders | D-62 (ownership matrix) |
| Spec Kit and superpowers plans | COMMON | Many repos | D-69 |
| Conventional Commits and PR flow | RECOMMENDED | math-racers, solfeo-exercises, family-assistant | D-67 |
| Committed tool caches or vendored skill bundles | ANTI-PATTERN | family-kitchen-recipes (`graphify-out/`), reminders2-app (`.claude/skills`) | `.gitignore` template |

## 11. Gaps present in every repository

These items were not found in any inspected repository. The platform fills them by recommendation, not by evidence:

1. A `CLAUDE.md` with real commands (D-66).
2. Scheduled database backups and a tested restore (D-23).
3. HSTS and security headers in the shared nginx (D-34).
4. Metrics, tracing and alerting beyond a disk alert.
5. A global Telegram error handler (D-56).
6. Telegram webhook usage (D-54).
7. i18n plural and currency rules (D-52).

## 12. Evidence quality

- High confidence: items read directly from configuration files and workflows (for example CI job structure, Dockerfile users, compose healthchecks).
- Medium confidence: items inferred from file names and history (for example "unused Alembic" in poetry-site).
- Not verified at runtime: any claim about a working or failing health check, a deployed system state, or a secret file's content.
