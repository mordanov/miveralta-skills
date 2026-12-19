# Group 2 notes: Telegram bots + small web tools (read-only analysis)

Source root: /Users/aleksandr/Local/web-projects. All repos read-only; no .env read (names only from .env.example / code).
Repos: file-uploader-bot, flight-search-bot, fuel-weather-bot, verdecora-bot, fitstars, Cooking_course, asmt_ase1_pdp.

Global facts (all 7 repos): no ruff / mypy / pyproject.toml / pre-commit / Makefile / alembic / dependabot / logging config file found in ANY repo (checked via `git ls-files`). All Dockerfiles run as root, none has HEALTHCHECK (except compose-level healthchecks in asmt_ase1_pdp), none multi-stage except asmt_ase1_pdp labs. Python 3.12-slim everywhere. All CI deploys to the same VPS: `cd /home/deploy/web-folders && docker compose pull <svc> && docker compose up -d --no-deps <svc>` via SSH; images go to `ghcr.io/mordanov/<name>`. The compose that actually runs the services lives in a separate repo `web-folders` (not in this group; only verdecora-bot and asmt_ase1_pdp carry their own compose).

Last-commit dates in the repo history are in 2026 (Jul-Dec).

---

## file-uploader-bot
- Purpose: Telegram bot that archives files posted in groups/channels to a "family archive" HTTP endpoint (OCR rename for PDFs starting "DOC" via OpenAI), transcribes audio/voice (OpenAI) with RU translation, plus Gmail polling (2 mailboxes), per-chat translation, `/search` over Gmail MCP. Python 3.12, python-telegram-bot 21.6 (+job-queue), asyncpg, aiohttp, openai 1.54, telethon (backfill.py).
- Last commit 2026-12-16; 59 commits. ~2.9k LOC incl. tests (flat layout: bot.py, config.py, db.py, gmail_*.py, voice.py, translation.py, backfill.py).

| practice | evidence | class | note |
|---|---|---|---|
| Dependency mgmt | `requirements.txt` mostly exact pins (`python-telegram-bot[job-queue]==21.6`, `aiohttp==3.10.5`) but `httpx>=0.23.0,<0.28.0`, `asyncpg>=0.29.0`, `google-auth>=2.0`, `html2text>=2024.0` ranges; `requirements-dev.txt` (`pytest==9.2.0`, `pytest-asyncio>=0.25`) | COMMON | pip + txt, no lock file, mixed pin style |
| Python version | `FROM python:3.12-slim`, CI `python-version: "3.12"` | COMMON | |
| Lint/format/typing | none (no ruff/mypy config) | missing | code uses type hints in config.py |
| pytest | `pytest.ini`: `asyncio_mode = auto`; tests split `tests/unit`, `tests/integration`, `tests/conftest.py` sets dummy env via `os.environ.setdefault("BOT_TOKEN","test-token")` | RECOMMENDED | split unit/integration + separate CI jobs is the best test layout in the bot group |
| Telegram mocking | integration tests use `monkeypatch.setattr(bot.voice,"transcribe",...)`, patch `bot.aiohttp.ClientSession`, fake `Builder` replacing `bot.ApplicationBuilder` to assert local-server URL; no real network | RECOMMENDED | monkeypatch of module attrs, hand-rolled fakes, no telegram test library |
| Config loading | `config.py`: frozen `@dataclass AppConfig/GmailConfig`, `field(repr=False)` on secrets, `ConfigError`, helper `_required/_boolean/_integer/_positive_integer`, validates email, rejects credential-bearing MCP URL; feature flag `GMAIL_ENABLED` | RECOMMENDED | strongest config-validation pattern across repos; hand-written (no pydantic) |
| Env names (.env.example) | BOT_TOKEN, ARCHIVE_URL, ARCHIVE_FOLDER_ID, ARCHIVE_API_KEY, TG_LOCAL_SERVER, OPENAI_API_KEY, OPENAI_MODEL, TELEGRAM_API_ID, TELEGRAM_API_HASH, TELEGRAM_SESSION, DATABASE_URL, GMAIL_ENABLED, GMAIL_ACCOUNTS, GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET, GMAIL_<ID>_EMAIL, GMAIL_<ID>_REFRESH_TOKEN, GMAIL_POLL_INTERVAL_SECONDS, GMAIL_NOTIFICATION_CHAT_ID, GMAIL_MCP_ENABLED, GMAIL_MCP_SERVER_URL, EMAIL_SOURCE_LANGUAGE | COMMON | .env.example has per-var comments; `.env` in .gitignore |
| Telegram mode | `app.run_polling()` in `main()`; `ApplicationBuilder().token().post_init().post_shutdown().build()` | COMMON | polling, no webhook |
| Local Bot API server | `TG_LOCAL_SERVER` -> `builder.base_url(f"{base}/bot").base_file_url(f"{base}/file/bot")`; `get_file(..., read_timeout=GET_FILE_TIMEOUT)`; warning logged if unset (20 MB limit); shared volume file read | PROJECT-SPECIFIC | many "fix:" commits (44e96ea..43dc758) show trial-and-error around large downloads |
| Handler organization | all handlers in single `bot.py` (352 lines): `CommandHandler("language"/"search")`, `CallbackQueryHandler(pattern=r"^lang:")`, `MessageHandler(filters.ChatType.GROUPS, handle_channel_post)`; business logic split into modules (voice.py, translation.py, gmail_*.py) | PROJECT-SPECIFIC | no routers/packages |
| callback_data | `f"lang:{code}"`, parsed with `query.data.split(":",1)[1]`, validated against `_LANGUAGE_LABELS` whitelist, `query.answer()` first | RECOMMENDED | prefix:value + regex pattern in handler |
| FSM / user state | no FSM/ConversationHandler. State in Postgres (`chat_languages`, `processed_emails`) via asyncpg pool stored in `app.bot_data["db_pool"]` | PROJECT-SPECIFIC | |
| DB / migrations | `db.py`: `CREATE TABLE IF NOT EXISTS` inside `init_db()` on startup, raw asyncpg SQL, `ON CONFLICT DO NOTHING`; `_dsn()` strips `postgresql+asyncpg://`; no Alembic, no ORM | PROJECT-SPECIFIC | DB optional: only created when Gmail enabled |
| Error handling | `try/except Exception: logger.exception(...)` then replies `"Search failed: {e}"` (leaks exception text to chat); no global `add_error_handler` found | ANTI-PATTERN (minor) | |
| Logging | `logging.basicConfig(level=INFO, format="%(asctime)s [%(levelname)s] %(message)s")` at import in bot.py; module loggers | COMMON | plain-text, no structured logs |
| Retries/rate limits for Telegram | not found (no AIORateLimiter, no retry loop); only request timeouts (`timeout=30` in httpx for MCP) | missing | |
| Auth / allowlist | Gmail `/search` described in CONTEXT.md as "permitted only in Notification chat", but `cmd_gmail_search` in bot.py does NOT compare chat id with `notification_chat_id` (grep: only used in gmail_polling.py). File handler filters `ChatType.GROUPS` only. No user allowlist | ANTI-PATTERN | doc/code mismatch; anyone in a chat with the bot can run /search |
| i18n | per-chat target language persisted in DB (`/language`, en/ru/es); bot UI strings are hard-coded English; OpenAI used to translate email/search output (`translation.py`) | PROJECT-SPECIFIC | |
| Docker | `python:3.12-slim`, single stage, `COPY *.py ./`, `CMD ["python","bot.py"]`, root user, no HEALTHCHECK, no .dockerignore (tests not copied because only *.py in root) | COMMON / smell | |
| Compose | none in repo (in web-folders) | - | |
| CI | `.github/workflows/tests.yml` (on push + PR; two jobs unit-tests, integration-tests; setup-python 3.12 with pip cache keyed on both requirement files; `permissions: contents: read`) and separate `build-deploy.yml` (on push main + workflow_dispatch; `concurrency: build-deploy-main`, cancel-in-progress; jobs build -> deploy, `needs: [build]`) | RECOMMENDED (tests) / CONFLICTING (deploy not gated by tests) | deploy does NOT depend on tests workflow; two independent workflows |
| Deploy | build-push `ghcr.io/mordanov/file-uploader-bot:latest`; SSH: `echo "${{ secrets.VPS_SSH_KEY }}" > ~/.ssh/id_rsa`, `ssh-keyscan -H $VPS_HOST >> known_hosts` (TOFU, not pinned), secrets interpolated directly in `run:` | COMMON / ANTI-PATTERN | uses `:latest` only (no rollback tag); ssh-keyscan weaker than fitstars' pinned `VPS_KNOWN_HOSTS` |
| Secret NAMES in CI | VPS_SSH_KEY, VPS_HOST, VPS_USER, GITHUB_TOKEN | COMMON | |
| Docs / AI | `CONTEXT.md` (domain glossary: Mailbox ID, Notification chat, Source language, Target language, Mailbox refresh token with `_Avoid_:` lines); `docs/superpowers/{specs,plans}/` dated spec+plan pairs; `docs/GMAIL.md`; no CLAUDE.md, no README | RECOMMENDED | DDD-style glossary + spec/plan workflow (superpowers) |
| Security | secrets `field(repr=False)`; refresh tokens only from env, never DB/logs (CONTEXT.md); `.gitignore` has .env, *.session | RECOMMENDED | Telethon `*.session` ignored |

Anti-patterns / smells: /search not restricted despite documented restriction; exception text echoed to chat; root container; no healthcheck; `:latest` only; deploy not gated on tests; `init_db` DDL at startup without migrations; no rate-limit handling; tests dir excluded from image only by accident (COPY *.py).
Missing: README, ruff/mypy, lockfile, Dockerfile healthcheck, non-root, error handler, webhook option, migrations.

Commit history style: early commits imperative `feat(voice): ...`; later conventional `feat:/fix:/refactor:/docs:/test:/chore:`; feature branches + PR merges (#1-#5) in the middle period.

---

## flight-search-bot
- Purpose: Telegram bot finding cheapest family flights using OpenAI Responses API with `web_search_preview` tool; per-user profiles (up to 5), daily "watch" job. Python 3.12, python-telegram-bot[job-queue]==21.6, openai>=1.30, psycopg2-binary, pydantic-settings.
- Last commit 2026-08-24; 9 commits. ~1.9k LOC (app/ package: config, db, formatting, main, models, search, strings).
- Genesis: repo root has `01_build_project.md`, `02_review_openai.md`, `03_test_search_quality.md`, `04_final_security_review.md`; README says "Use these prompts in GitHub Copilot Agent mode in order" -> project was generated by sequential prompts (build, review, quality, security).

| practice | evidence | class | note |
|---|---|---|---|
| Dependency mgmt | `requirements.txt`: `openai>=1.30.0`, `python-telegram-bot[job-queue]==21.6`, `psycopg2-binary>=2.9.9`, `pydantic>=2.0`, `pydantic-settings>=2.0`, `tzdata`, `pytest>=8.0`, `pytest-asyncio>=0.24.0` | ANTI-PATTERN | mostly unpinned ranges; pytest in runtime requirements (ends up in prod image) |
| Python | `python:3.12-slim` | COMMON | |
| Structure | `app/` package with `python -m app.main`; Dockerfile `COPY app/ ./app/` | RECOMMENDED | package layout better than flat bots |
| Config | `app/config.py`: pydantic-settings `BaseSettings` `Config()` singleton at import, `field_validator` for `OPENAI_SEARCH_CONTEXT_SIZE`, `allowed_user_ids()` parser | RECOMMENDED | typed env with defaults (`OPENAI_MODEL=gpt-4o`) |
| Env names | TELEGRAM_BOT_TOKEN, OPENAI_API_KEY, DATABASE_URL, OPENAI_MODEL, OPENAI_SEARCH_CONTEXT_SIZE, WATCH_SEND_HOUR, WATCH_SEND_MINUTE, WATCH_TIMEZONE, ALLOWED_TELEGRAM_USER_IDS (+ code-only: MAX_PROFILES_PER_USER, OPENAI_MAX_CONCURRENT_SEARCHES) | COMMON | .env.example DATABASE_URL has placeholder password `change-me` (not real) |
| Telegram mode | `app.run_polling()`; daily job `app.job_queue.run_daily(_watch_job, time=send_time, name="watch_job")` | COMMON | |
| Handler organization | ~17 `CommandHandler`s in `main()` of `app/main.py` (454 lines); 2 `CallbackQueryHandler`s with patterns `^lang_` and `^profile_` | PROJECT-SPECIFIC | all-in-one-file |
| callback_data | `"lang_en"`, `"profile_select_{slot}"`, `"profile_new"` (underscore-joined, parsed by string ops) | CONFLICTING (vs `lang:` colon style in other bots) | |
| FSM/state | no FSM; commands with args (`/set_origins MAD,VLC`, `/set_dates ...`); state in Postgres tables `users`, `profiles` (active_profile_slot) | PROJECT-SPECIFIC | |
| DB / migrations | psycopg2 sync connection per call (`psycopg2.connect(config.database_url)` in `get_connection`), `init_schema()` runs `CREATE TABLE IF NOT EXISTS` + inline `ALTER TABLE ... ADD COLUMN IF NOT EXISTS language/active_profile_slot` (poor-man's migrations); array columns `TEXT[]`; no Alembic/ORM | ANTI-PATTERN-ish | sync DB calls inside async handlers |
| Auth | `ALLOWED_TELEGRAM_USER_IDS` -> `_is_allowed()`; `_require_auth(update)` at top of commands; empty value = allow all (comment in .env.example) | RECOMMENDED w/ caveat | fail-open default |
| i18n | `app/strings.py` dict `STRINGS["en"|"ru"]` + `t(key, lang)`; language stored per user; `/language` inline buttons | RECOMMENDED | simple dict i18n |
| LLM integration | `search.py`: `client.responses.create(... tools=[{"type":"web_search_preview", search_context_size}])`, `OPENAI_MAX_CONCURRENT_SEARCHES` semaphore + `asyncio.gather(return_exceptions)`, per-group try/except with `logger.error/exception`, empty-output handling | PROJECT-SPECIFIC | model name configurable |
| Logging | `logging.basicConfig(level=INFO, ...)` in main.py; debug logging of full OpenAI output (`logger.debug("OpenAI full output ...")`); commits "debugging LLM request/response" | COMMON / smell | possible sensitive data in debug logs |
| Tests | `tests/` (config, formatting, models); `pytest.ini`: `asyncio_mode=auto`, `testpaths=tests`; pure-function tests only; no handler/Telegram mocking, no search tests | partial | |
| Docker | `python:3.12-slim`, single stage, root, no HEALTHCHECK | COMMON / smell | |
| CI | only `build-deploy.yml` (build -> deploy, same template as file-uploader-bot); NO test job | ANTI-PATTERN | tests never run in CI |
| Deploy | `ghcr.io/mordanov/flying-search-bot:latest` (note image name `flying-` vs repo `flight-`), SSH `docker compose pull flying-search-bot && up -d --no-deps` | COMMON | naming drift repo vs image/service |
| Docs | README is only the 4-prompt index (no run/deploy instructions); no CLAUDE.md | missing | |
| Security | prompt 04_final_security_review.md exists (AI-generated review); .gitignore present | - | |

Anti-patterns: unpinned deps, pytest in runtime requirements, fail-open allowlist, sync psycopg2 in async handlers, no CI tests, README doesn't describe the app, repo/image naming mismatch.
Missing: ruff/mypy, migrations tool, error handler, rate-limit/retry for Telegram, healthcheck, non-root, handler/search tests.

---

## fuel-weather-bot
- Purpose: multi-user Telegram "Geo Info Bot" (Spain): fuel prices + forecast (Málaga default), weather/sea/air/pollen/electricity/EV/fire/parking/traffic/beach providers, earthquakes (EMSC), weekly budget report (reads a separate budget DB), moon phases. Python 3.12, python-telegram-bot[job-queue]==21.6, psycopg2, requests+httpx, numpy, matplotlib.
- Last commit 2026-11-27; 30 commits. ~2.8k LOC non-test. Packages: `handlers/`, `geo/` (provider plugin architecture), `fuel/`; several top-level compat shims.

| practice | evidence | class | note |
|---|---|---|---|
| Dependency mgmt | `requirements.txt` fully pinned: `python-telegram-bot[job-queue]==21.6`, `httpx==0.28.1`, `requests==2.34.2`, `psycopg2-binary==2.9.12`, `numpy==2.5.1`, `matplotlib==3.9.4`, `pytest-asyncio==0.24.0` | RECOMMENDED (pinning) / smell | pytest-asyncio in runtime file but `pytest` itself absent from requirements; no dev file |
| Config | scattered `os.environ.get(...)` at import time in many modules (db.py, geo/commands.py, handlers/scheduling.py, terremoto.py, fuel/providers.py); `bot.py` docstring lists env vars; `TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]` | ANTI-PATTERN (config scattered) | no .env.example in repo |
| Env names | TELEGRAM_BOT_TOKEN, DATABASE_URL, PROVINCE_CODE, MUNICIPIO_NAME, SEND_HOUR, SEND_MINUTE, DEFAULT_LAT, DEFAULT_LON, SEARCH_RADIUS_KM, EARTHQUAKE_CACHE_FILE, TERREMOTO_MIN_MAGNITUDE/POLL_SECONDS/MINLAT/MAXLAT/MINLON/MAXLON, CSV_URL, SNAPSHOT_DIRECTORY, CACHE_RETENTION_DAYS, ENABLE_PRECIOIL_FALLBACK, PRECIOIL_API_URL, REQUEST_TIMEOUT, OPENCHARGEMAP_API_KEY, FIRMS_MAP_KEY, BUDGET_DATABASE_URL | COMMON | documented only in code |
| Telegram mode | `ApplicationBuilder().token().post_init().build()`; `app.run_polling()` | COMMON | |
| Handler organization | `handlers/` package by feature (fuel_commands, user_settings, scheduling, earthquake, budget_report) + `geo/commands.py::register_handlers(app)`; `bot.py` (123 lines) is thin wiring | RECOMMENDED | best handler split among the PTB bots |
| Provider plugin pattern | `geo/provider.py`: ABC `GeoDataProvider` (`provider_name`, `cache_ttl`, `get_data()` never raises -> `GeoResult.failure`, `healthcheck`); `geo/aggregator.py`: `GeoDataAggregator` runs providers concurrently with per-provider timeout (default 10 s) + `GeoCache` TTL; one file per provider in `geo/providers/` | RECOMMENDED | clean extensible design |
| callback_data | `f"lang:{code}"` with `CallbackQueryHandler(cb_language, pattern=r"^lang:")` | COMMON | |
| State | no FSM; users table (home lat/lon, province, municipio, lang, tz offset, notify time) in Postgres; `reschedule_user(app,user)` registers per-user `run_daily` jobs at startup for all users; weekly cron via `job_queue.run_custom(job_kwargs={"trigger":"cron","day_of_week":"sun",...})` | PROJECT-SPECIFIC | |
| DB | `db.py` psycopg2 `@contextmanager get_connection()` with commit/rollback/close (commit 8fd83d8 "close db connections after each use"); `init_schema()` raw DDL on start; no pool, no Alembic | COMMON | |
| Persistence extra | earthquake seen-IDs backed up to JSON file (`EARTHQUAKE_CACHE_FILE`) "persists across DB wipes"; `seed_earthquake_cache_if_empty()` + commit "skip alerts older than 30 days on restart" | PROJECT-SPECIFIC | restart de-dup concerns |
| Backward-compat shims | `fuel_api.py`, `fuel_providers.py`, `geo_commands.py` re-export new packages (`# Backwards-compat shim`), both copied by Dockerfile; created in commit 8e95e9c "refactoring" | ANTI-PATTERN (temporary hack left in) | duplicate module surface |
| i18n | `i18n.py` (412 lines) `SUPPORTED_LANGUAGES = {"en","es","ru"}`, `_T[lang][key]` dict; `/language` inline keyboard | RECOMMENDED | 3 languages |
| Auth | none found: public bot, any user can register; no allowlist | PROJECT-SPECIFIC | calls external APIs per user |
| Error handling | providers never raise (GeoResult.failure); per-provider timeout; no `add_error_handler` found | partial | |
| Logging | `logging.basicConfig(level=INFO, format="%(asctime)s %(levelname)s %(message)s")` | COMMON | |
| set_my_commands | `_BOT_COMMANDS` list of 24 `BotCommand` registered in `post_init` | RECOMMENDED | also in file-uploader-bot |
| Tests | `tests/test_geo_platform.py` (module docstring lists coverage; mocks external HTTP with `unittest.mock`/`patch`, `AsyncMock`, mentions pytest-httpx), `test_fuel_providers.py`, `test_moon.py`; `pytest.ini`: `asyncio_mode=auto`, `testpaths=tests`; no Telegram handler tests | partial | |
| Docker | `python:3.12-slim`, root, no healthcheck; `COPY` of explicit file list (bot.py db.py ... fuel/ handlers/ geo/) -> new top-level module forgotten = broken image (commit fbe8b04 "docker fix"; file-uploader-bot had same bug 454f5d7) | ANTI-PATTERN | prefer `COPY . .` + .dockerignore or package layout |
| CI | only `build-deploy.yml` (build -> deploy), no tests job | ANTI-PATTERN | |
| Deploy | `ghcr.io/mordanov/fuel-weather-bot:latest`; same SSH template | COMMON | |
| AI instructions | `CLAUDE.md` = generic "behavioral guidelines to reduce common LLM coding mistakes": 1 Think Before Coding, 2 Simplicity First, 3 Surgical Changes, 4 Goal-Driven Execution; + `EXAMPLES.md` with good/bad LLM examples. No project-specific info (stack, commands) | RECOMMENDED (as general rules) | Karpathy-style template; not project-aware |
| Docs | no README; `bot.py` docstring documents env vars; commit f132c4c "fix + diagram" but no diagram file found in `git ls-files` | missing | |

Anti-patterns: scattered env reads; compat shims; explicit COPY list in Dockerfile; no CI tests; no .env.example; no README; commit messages terse ("fix", "fix api 2", "missed file"); runtime deps include test plugin; secrets-by-API-key for 3rd-party in env only (good).
Missing: .env.example, README, ruff/mypy, healthcheck, non-root, error handler, per-user rate limiting, auth.

---

## verdecora-bot
- Purpose: notifier. Polls Verdecora events API (store #28) every `CHECK_INTERVAL` seconds, announces new events to a single chat (photo+caption or text). Python 3.12, python-telegram-bot==21.6, aiohttp==3.10.5. Single file `bot.py` 217 lines.
- Last commit 2026-07-16; 6 commits.

| practice | evidence | class | note |
|---|---|---|---|
| Dependency mgmt | `requirements.txt`: `python-telegram-bot==21.6`, `aiohttp==3.10.5` (exact pins, 2 deps); CI installs `pytest pytest-asyncio` unpinned inline | COMMON | |
| Config | `os.environ["CHAT_ID"]`, `TELEGRAM_TOKEN`, `CHECK_INTERVAL` (compose default `${CHECK_INTERVAL:-300}`; .env.example sets 21600) | COMMON | token var named TELEGRAM_TOKEN here vs TELEGRAM_BOT_TOKEN / BOT_TOKEN elsewhere (naming inconsistent across bots) |
| Env names | TELEGRAM_TOKEN, CHAT_ID, CHECK_INTERVAL | | .env.example has placeholder values |
| Telegram mode | custom async `main()`: `Application`, `add_handler(CommandHandler("time", time_command))`, manual `app.updater.start_polling()` + own `check_loop(bot)` with `asyncio.sleep(CHECK_INTERVAL)` (not JobQueue) | CONFLICTING (vs JobQueue in other bots) | hand-rolled loop |
| State | JSON file `/data/seen_events.json` on named volume `bot-data`; `load_seen_events` tolerant of missing/corrupt file; first run seeds silently to avoid flood | PROJECT-SPECIFIC | simple, no DB; non-atomic write (`json.dump` direct) |
| Auth | single hard-wired `CHAT_ID`; `/time` command not restricted | PROJECT-SPECIFIC | |
| Error handling | fetch wrapped with `raise_for_status` + `json(content_type=None)`; loop continues after errors with logging | COMMON | |
| Logging | `logging.basicConfig(level=INFO, ...)`; Dockerfile `CMD ["python","-u","bot.py"]` unbuffered | COMMON | |
| Tests | `tests/test_bot.py` 266 lines; `unittest.mock` `AsyncMock`/`MagicMock`/`patch.object(bot,"STATE_FILE",...)`; aiohttp session faked via `mock_response.__aenter__`; `pytest.ini` `asyncio_mode = auto` (no trailing newline) | RECOMMENDED | Telegram Bot replaced by mock; no real network |
| Docker | `python:3.12-slim`, `COPY bot.py .`, `VOLUME ["/data"]`, root, no healthcheck | COMMON / smell | |
| Compose | `docker-compose.yml`: service `verdecora-bot`, `build: .`, `image: verdecora-bot:latest`, `container_name`, `restart: unless-stopped`, env interpolation `${TELEGRAM_TOKEN}`, named volume `bot-data:/data`; no network/healthcheck/depends_on | COMMON | only bot with own compose (standalone dev run); prod uses web-folders compose |
| CI | `tests.yml` (push+PR, one job "Unit Tests", env `TELEGRAM_TOKEN: test-token`, `CHAT_ID: "123456"`, `pytest tests/ -v --tb=short`) + `build-deploy.yml` (build -> deploy). History: commit 211e5af "new deployment script" replaced `deploy-vps.yml` (116 lines) and `ci.yml` -> `tests.yml`, standardizing on the shared 2-job template | COMMON | deploy not gated by tests |
| Docs | README.md with ASCII data-flow diagram, "How It Works", project structure, prerequisites | RECOMMENDED | best README in the bot group |

Anti-patterns: root, no healthcheck, non-atomic state write, unpinned test deps in CI, hand-rolled loop, `:latest`.
Missing: ruff/mypy, structured config, non-root, healthcheck, retry/backoff beyond fixed interval.

---

## fitstars
- Purpose: private "family fitness platform": (1) downloader (Playwright login + core API + S3 upload, jinja2 render) producing static catalogue/manifest, (2) JWT-gated FastAPI server `server/` serving catalogue + TV pairing API + favorites/history (SQLite), (3) Android TV client (Kotlin, Gradle) with in-app self-update. Python 3.12, FastAPI 0.115.5, uvicorn 0.32.1, pyjwt 2.10.0, boto3, qrcode, Kotlin/Android (JDK 17, SDK 35).
- Last commit 2026-12-15; 56 commits; 101 tracked files (27 under android-tv/).

| practice | evidence | class | note |
|---|---|---|---|
| Dependency mgmt | `requirements.txt` (downloader) fully unpinned (`playwright`, `httpx`, `boto3`...); `server/requirements.txt` pinned (`fastapi==0.115.5`, `uvicorn[standard]==0.32.1`, `pyjwt==2.10.0`, `python-multipart==0.0.20`, `qrcode==8.2`; `boto3` unpinned); `requirements-dev.txt` = `-r requirements.txt -r server/requirements.txt pytest>=8,<10` | RECOMMENDED (split by deployable) / smell (unpinned) | runtime image only gets server reqs |
| Python | 3.12 (CI + Dockerfile) | COMMON | |
| Structure | `fitstars/` (downloader package), `server/` (FastAPI app factory `create_app(...)` with injectable secret/user/password/state_dir/release_dir), `templates/`, `tests/`, `android-tv/`, `.github/scripts/` | RECOMMENDED | app-factory pattern enables tests |
| Docker | `python:3.12-slim`, `COPY server/ ./server/`, `EXPOSE 8000`, `CMD uvicorn server.main:create_app --factory --host 0.0.0.0 --port 8000 --proxy-headers`; root; no HEALTHCHECK in image (health checked externally via `/health` returning `{"ok":true}`) | COMMON / smell | `.dockerignore` whitelist style: `**` then `!Dockerfile`, `!server/`, `server/**`, `!server/*.py` | 
| .dockerignore | deny-all + allow-list | RECOMMENDED | |
| Env names (.env.example) | GC_EMAIL, GC_PASSWORD, S3_MEDIA_BASE_URL, S3_ACCESS_KEY, S3_SECRET_KEY; server/compose side: JWT_SECRET, FITSTARS_WEB_USERS_JSON, FITSTARS_IMAGE_REPOSITORY, FITSTARS_IMAGE_TAG, FITSTARS_GC_EMAIL, FITSTARS_GC_PASSWORD, FITSTARS_DATA_ROOT; CI secrets VPS_HOST, VPS_USER, VPS_SSH_KEY, VPS_KNOWN_HOSTS, FITSTARS_TV_KEYSTORE_BASE64, FITSTARS_TV_STORE_PASSWORD, FITSTARS_TV_KEY_ALIAS, FITSTARS_TV_KEY_PASSWORD | COMMON | compose var prefixes (`FITSTARS_`) namespace per project in shared .env |
| CI workflow | `FitStars Web CI/CD`: triggers PR->main and push main; jobs `test` (pytest + `bash -n` on deploy scripts) , `android-unit-tests` (`./gradlew --no-daemon testDebugUnitTest`, timeout 20), `deploy` (`if push && ref main`, `needs: test`, `environment: production`, `concurrency: fitstars-production`, timeout 30), `release-android` (`needs: [deploy, android-unit-tests]`, signs & publishes APK when inputs change). `persist-credentials: false` on checkout; `permissions: contents: read, packages: write`; job-level `timeout-minutes` | RECOMMENDED | the only repo with tests-gated deploy, GitHub environment, pinned host keys |
| Deploy | image tagged by full SHA `ghcr.io/mordanov/fitstars-course:${{ github.sha }}`; script `.github/scripts/deploy-web.sh` piped over SSH (`bash -s -- $GITHUB_SHA`) with `StrictHostKeyChecking=yes`, `BatchMode`, `IdentitiesOnly`, key in `mktemp -d` removed via trap, `umask 077`; remote: `flock` lock, validates sha regex `^[0-9a-f]{40}$`, `docker pull`, `docker compose up -d --no-deps --no-build --pull never`, health check `curl --retry 6 /health` and verifies running image == target, auto-rollback to previous tag via `trap cleanup EXIT`, persists `FITSTARS_IMAGE_TAG` into `.env` via awk | RECOMMENDED | best deployment script in the group: immutable tags, health gate, rollback, lock |
| Docs drift | `DEPLOY.md` still says "builds a versioned local image via SSH ... without registry" while workflow now pushes to GHCR (commit f49e675 "Build and push Docker image to ghcr.io instead of building on VPS") ; `CLAUDE.md` says "No automated tests" while `tests/` has 8 test files and CI runs pytest | ANTI-PATTERN (stale docs) | |
| Server security | JWT (HS256) cookie `httponly`, `secure=secure_cookies` (default True, test asserts `"; Secure"` behind TLS proxy), `samesite="lax"`; `secrets.compare_digest` for password and CSRF token; `hmac.digest` for pairing tokens; SQLite-backed rate limits (`SQLitePairings._attempt`, `PairingThrottled`, `limit_redeem`); presigned S3 URLs (`HetznerSigner`); FastAPI Query bounds (`le=100`) | RECOMMENDED | |
| Data | SQLite files `tv.sqlite3`, `profiles.sqlite3` on state volume; no Alembic | PROJECT-SPECIFIC | |
| Tests | `tests/test_*.py` (tv_api, pairing, publish, media, privacy_migration, updates, catalogue_profile); `fastapi.testclient.TestClient(create_app(secret="test-key-with-no-real-credentials", ..., state_dir=tmp_path/...))`; no pytest.ini/conftest found; Kotlin unit tests in `android-tv/app/src/test` | RECOMMENDED | tmp_path-isolated state, fake secrets |
| TV contract | `server/tv_contract.json` + `server/contracts.py` + Kotlin `Contracts.kt`/`ContractsTest.kt` | RECOMMENDED | shared contract file across languages |
| Docs / AI | `CLAUDE.md` (Project, Communication: reply in Russian, code/comments/commits/logs English; Hard rules: never commit secrets, required .gitignore entries, no DRM bypass, polite scraping limits, read-only; Stack; Domain glossary; Behaviour requirements; Workflow); `CONTEXT.md` glossary with `<!-- source: file:line -->` anchors and `_Avoid_:`; `data_flow.md`, `state_machines.md`, `DEPLOY.md`, README, `docs/superpowers/{specs,plans}` | RECOMMENDED | richest AI/doc setup |
| Logging | not found in server (no logging config) | missing | |
| Git flow | PR merges (#1-#5) with branch protection ruleset documented in DEPLOY.md (require PR, `test` check, no bypass) | RECOMMENDED | |

Anti-patterns: root container, no HEALTHCHECK, unpinned downloader deps and `boto3`, stale DEPLOY.md/CLAUDE.md, inline HTML (login page string template in server/main.py, 417 lines).
Missing: ruff/mypy, logging, Docker HEALTHCHECK, non-root user, pytest config file, compose in repo (snippet in DEPLOY.md only).

---

## Cooking_course
- Purpose: personal offline copy of a bought GetCourse school (Playwright + yt-dlp + ffmpeg) -> static HTML in `offline/`; then a small JWT-gated FastAPI server (`server/main.py`, 132 lines) serves it on VPS; media on Hetzner S3. Python 3.12, FastAPI 0.115.5, uvicorn 0.32.1, pyjwt 2.10.0. Precursor of fitstars (same GC_/S3_ env names, same CLAUDE.md structure).
- Last commit 2026-11-07; 20 commits (start "Phase 0: project scaffold", "Phase 1: reconnaissance script", "Phase 2: full downloader" -> phased PROMPT.md workflow).

| practice | evidence | class | note |
|---|---|---|---|
| Dependency mgmt | root `requirements.txt` unpinned (playwright, python-dotenv, beautifulsoup4, jinja2, httpx); `server/requirements.txt` pinned (fastapi==0.115.5, uvicorn[standard]==0.32.1, pyjwt==2.10.0, python-multipart==0.0.20) | COMMON (same split as fitstars) | |
| Docker | `python:3.12-slim`, `COPY server/main.py .`, `RUN mkdir -p offline` (volume at runtime), `CMD uvicorn main:app ... --proxy-headers`, root, no healthcheck | COMMON / smell | |
| Env names | GC_EMAIL, GC_PASSWORD, S3_MEDIA_BASE_URL, S3_ACCESS_KEY, S3_SECRET_KEY; server: JWT_SECRET (+ compose names COOKING_GC_EMAIL, COOKING_GC_PASSWORD, COOKING_JWT_SECRET in DEPLOY.md) | COMMON | S3_MEDIA_BASE_URL in .env.example holds a concrete bucket URL (non-secret) |
| Server security | `_SECRET = os.environ["JWT_SECRET"]` (fail fast), `jwt.decode(..., algorithms=["HS256"])`, cookie `httponly=True, samesite="lax"` but NO `secure=True`; maintenance page when `offline/index.html` missing | CONFLICTING (fitstars later fixed with secure cookies; commit 2106af4 "keep web login cookies secure behind nginx") | |
| CI | single `build-deploy.yml`: `paths:` filter (`server/**`, `Dockerfile`, workflow itself), buildx, `build-push-action@v6` with `cache-from/to: type=gha`, single job build+deploy, same SSH template | RECOMMENDED (path filter, GHA cache) | no tests (none exist) |
| Deploy | `:latest` + `docker compose pull cooking-course`; content (offline/) rsynced manually to `/srv/cooking-course/offline/` per DEPLOY.md (`rsync -avz --exclude='*/media/'`) | PROJECT-SPECIFIC | content separate from image |
| Tests | none; `CLAUDE.md` workflow implies manual verification | missing | |
| Repo hygiene | `.idea/` files tracked (7 files) despite being IDE state | ANTI-PATTERN | |
| Docs / AI | `CLAUDE.md` (Russian replies, English code; hard rules: never commit/print secrets, `.gitignore` must contain .env,.auth/,offline/,recon/,.venv/...; no DRM bypass; polite crawling 1-3 s random pause, exp. backoff on 429/5xx, never parallelise logins, stop after two logouts; read-only, no form posts except login); `PROMPT.md` phased task with approval stops (Phase 0 setup, Phase 1 recon STOP, ...); `DEPLOY.md`; README | RECOMMENDED | phase-gated prompt + hard-rules CLAUDE.md pattern |
| Incremental design | manifest.json as source of truth; commit 21f7907 "Incremental: parser_version + file-existence carry-forward" | PROJECT-SPECIFIC | |
| Rename lesson | commit a8ef243 "rename gc/ -> gcd/ (conflicts with Python built-in gc module)" | note | avoid stdlib name collisions |

Anti-patterns: no secure cookie flag, tracked .idea/, no tests, root, `:latest`.
Missing: tests, ruff/mypy, healthcheck, logging config in server.

---

## asmt_ase1_pdp
- Purpose: "Technology Training Labs": 5 independent learning labs (indexes, ai-architecture, cache, harness-signals, architecture-signals), each React 19 + Vite 7 frontend and FastAPI backend, behind an nginx gateway launcher. Not a bot. Python 3.12, FastAPI 0.121.3, uvicorn 0.38.0, pydantic 2.14.4; Node 22 (build) / Node 20 (CI), Playwright 1.66.0 e2e.
- Last commit 2026-12-15; 35 commits (conventional `feat:/fix:/build:/test:/chore:`, PR #1 merge). 179 tracked files. Entire thing built via `docs/superpowers/{specs,plans}` (one spec + 6 plans, all dated 2026-12-15).

| practice | evidence | class | note |
|---|---|---|---|
| Dependency mgmt | per-lab `backend/requirements.txt` fully pinned (`fastapi==0.121.3`, `uvicorn[standard]==0.38.0`, `pydantic==2.14.4`), `requirements-dev.txt` (`-r requirements.txt`, `httpx==0.28.1`, `pytest==8.4.2`); frontend `package-lock.json` + `npm ci`; package.json exact versions (`react 19.2.0`, `vite 7.2.2`, `@playwright/test 1.66.0`) | RECOMMENDED | only repo with fully pinned everything and lockfile |
| Structure | monorepo `labs/<lab>/{backend/app,backend/tests,frontend,Dockerfile,.dockerignore}`; `nginx/` gateway; `scripts/`; contract modules `*_contracts.py`, `schemas.py`, `repository.py`, `main.py` per lab | RECOMMENDED | consistent per-lab skeleton |
| Docker | multi-stage: `node:22-alpine AS frontend` (`npm ci`, `npm run build`) -> `python:3.12-slim` copy `dist` to `./static`, `ENV PYTHONUNBUFFERED=1`, `EXPOSE 8000`, `CMD uvicorn app.main:app`; root; per-lab `.dockerignore` (node_modules, dist, tests, `.git`, `**/.env`, `!**/.env.example`) | RECOMMENDED (multi-stage, layer-cache-friendly copy order) / smell (root) | gateway: `nginx:1.28-alpine` |
| Compose (`compose.yaml`) | services gateway (ports `8080:80`, ro-mounted nginx.conf), 5 labs built from `./labs/<x>`; named volumes `harness_signals_data`, `architecture_signals_data`; env `SIGNAL_DATABASE_PATH=/data/signals.db`; healthchecks on every service (`python -c urllib.request.urlopen('http://localhost:8000/api/health')`, interval 5s, timeout 2s, retries 10; gateway uses `wget -q -O /dev/null`); no custom networks, no depends_on (intentional: fault isolation) | RECOMMENDED | only repo with compose healthchecks |
| nginx gateway | `resolver 127.0.0.11 valid=30s`, `set $lab_upstream <svc>` variable + `proxy_pass http://$lab_upstream:8000` so missing upstream does not stop nginx start; `error_page 502 503 504 = @lab_unavailable` returns `503 "<lab> lab unavailable"` text/plain; timeouts `proxy_connect_timeout 5s`, `proxy_read_timeout 30s`; forwards Host/X-Real-IP/X-Forwarded-* | RECOMMENDED | documented fault isolation; verified by `scripts/test-gateway-isolation.sh` |
| Health endpoint | `GET /api/health` -> `HealthResponse(status="ok", lab=LAB_ID)` in every lab | RECOMMENDED | |
| CI/CD | single `build-deploy.yml`: jobs `backend-tests` (matrix over 5 labs, `python -m pytest` in each backend dir - commit 4faf9da fixed `ModuleNotFoundError` by using `python -m pytest`), `frontend-tests` (matrix, `npm ci`, `npx playwright install --with-deps chromium`, `npx playwright test`; `needs_backend` flag for cache lab), `build` (`needs: [backend-tests, frontend-tests]`, matrix of 6 images -> `ghcr.io/mordanov/engym-<name>:latest`), `deploy` (`needs: [build]`; pulls and `up -d --no-deps` 6 named services, then `docker image prune -f \|\| true`) ; `concurrency` + `permissions` as in other repos | RECOMMENDED | the only repo in the group where tests and deploy are in ONE workflow with `needs` chain; matrix builds |
| Env | `.env.example` contains only commented `SIGNAL_DATABASE_PATH`; `.gitignore`: asmt_ase/, .superpowers/, .worktrees/, __pycache__/, node_modules/, dist/, .venv/, .env | COMMON | |
| Backend tests | per lab `backend/tests/test_api_contract.py`, `test_*_api.py`, domain tests, HTML fixtures (`tests/fixtures/dear-architects-*.html`) for ingestion; no pytest.ini found | RECOMMENDED | contract tests + recorded fixtures |
| E2E | Playwright `playwright.config.js` per lab, `tests/*.spec.js`; cache lab config starts backend via `webServer` | RECOMMENDED | |
| Smoke | `scripts/smoke-suite.sh`: POSIX sh, `set -eu`, `trap cleanup 0`, retry `max_attempts=40`, curl `--fail --max-time`; `scripts/test-gateway-isolation.sh` runs `docker compose down` on exit | RECOMMENDED | |
| Data | SQLite at `SIGNAL_DATABASE_PATH` on named volume (`SignalStore.from_environment()`); no Alembic | PROJECT-SPECIFIC | |
| Security (ingestion) | `harness-signals/.../source_adapter.py`: `allowed_hosts` allowlist, https-only (`parts.scheme != "https"` rejected), rejects URLs with username/password, text truncated `[:500]`; `source_config.json`; API `Query(max_length=50)` | RECOMMENDED | SSRF-conscious scraping of public metadata |
| Docs / AI | README (start, stop, labs), `CONTEXT.md` (glossary Lab/Scenario/Learner/Signal/Observation with `_Avoid_:`), `docs/superpowers/specs/2026-12-15-technology-training-labs-design.md` + 6 plans; no CLAUDE.md | RECOMMENDED | |
| Deploy to VPS | same SSH template (ssh-keyscan, id_rsa file) | COMMON | `:latest` only; `engym-` image prefix vs service names |

Anti-patterns: root in app containers, `:latest` tags only, nginx gateway image `engym-gateway` built from `nginx/` context but compose builds none for gateway locally (uses image: nginx + mounted conf) while CI builds `nginx/Dockerfile` - two different paths; Node 22 in Dockerfile vs Node 20 in CI (version drift); ssh-keyscan trust-on-first-use.
Missing: ruff/mypy/eslint, pytest config file, non-root, logging config, backend dependency scanning.

---

## Cross-repo observations for this group

### Bot comparison (4 Telegram bots)
| aspect | file-uploader-bot | flight-search-bot | fuel-weather-bot | verdecora-bot |
|---|---|---|---|---|
| framework | python-telegram-bot 21.6 | PTB 21.6 | PTB 21.6 | PTB 21.6 |
| mode | `run_polling()` | `run_polling()` | `run_polling()` | manual `Application` + `updater.start_polling()` + own loop |
| scheduler | JobQueue `run_repeating` (Gmail) | JobQueue `run_daily` | JobQueue `run_daily` per user + `run_custom` cron + `run_repeating` | `asyncio.sleep` loop |
| webhook | no | no | no | no |
| state | Postgres (asyncpg pool in `bot_data`) | Postgres (psycopg2 sync) | Postgres (psycopg2 ctx-manager) + JSON backup | JSON file on volume |
| FSM/ConversationHandler | none | none | none | none |
| callback_data | `lang:xx` | `lang_xx`, `profile_select_N` | `lang:xx` | none |
| config | validated frozen dataclasses | pydantic-settings | scattered `os.environ` | `os.environ` module constants |
| auth | none/doc mismatch | `ALLOWED_TELEGRAM_USER_IDS` (empty = open) | none | fixed `CHAT_ID` |
| i18n | per-chat language, mostly English UI + LLM translation | dict en/ru | dict en/es/ru | none |
| tests | unit+integration, CI | pure-function only, no CI | geo/provider tests, no CI | mocks, CI |
| rate-limit/retry for Telegram | not found | not found | not found | not found |
| `set_my_commands` | yes | not found | yes | not found |

Observations:
- Every bot uses python-telegram-bot==21.6 pinned (same version), polling only, Python 3.12-slim, no webhook, no aiogram/telebot anywhere; no ConversationHandler/FSM anywhere (state = DB columns, commands with args, or inline-button callbacks).
- Command-argument UX (`/set_origins MAD,VLC`, `/home <lat> <lon>`, `/time HH:MM`) is preferred over multi-step dialogs.
- No bot has a global error handler (`add_error_handler`), Telegram-API retry/backoff, or AIORateLimiter.
- DB access styles diverge (asyncpg pool / sync psycopg2 per call / ctx-manager psycopg2 / file) -> CONFLICTING; none uses SQLAlchemy or Alembic; schema is created idempotently at startup (`CREATE TABLE IF NOT EXISTS`, `ADD COLUMN IF NOT EXISTS`). Env var for token: `BOT_TOKEN`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_TOKEN` -> CONFLICTING naming.
- Logging identical everywhere: `logging.basicConfig(level=INFO, format=...)`; no JSON logs, no monitoring/metrics/alerts, no Sentry.
- Shared CI/CD template (copy-pasted in 7 repos): `build-deploy.yml`, trigger push main + workflow_dispatch, `concurrency: build-deploy-main` with cancel-in-progress, `permissions: contents: read, packages: write`, docker/login-action@v3 + build-push-action@v5 -> `ghcr.io/mordanov/<name>:latest`, SSH deploy to `/home/deploy/web-folders` with `docker compose pull <svc> && up -d --no-deps <svc>`. Secrets: VPS_SSH_KEY, VPS_HOST, VPS_USER (+GITHUB_TOKEN). Variants: fitstars (SHA tags, env `production`, pinned known_hosts, rollback, health gate, tests gate), asmt_ase1_pdp (tests->build matrix->deploy chain), Cooking_course (path filter + GHA cache).
- Tests-before-deploy: only fitstars and asmt_ase1_pdp enforce it. file-uploader-bot and verdecora-bot have a separate tests.yml that does not gate deploy; flight-search-bot, fuel-weather-bot, Cooking_course have no CI tests.
- Dockerfile traits shared by all: root user, no HEALTHCHECK, `pip install --no-cache-dir`, requirements copied before source (good layer caching), single stage (except labs). Explicit-file COPY lists caused two "missing module" fix commits (file-uploader-bot 454f5d7, fuel-weather-bot fbe8b04).
- Dependency pinning: ranges and unpinned in flight-search-bot, fitstars downloader, Cooking_course root; exact pins in fuel-weather-bot, verdecora-bot, asmt_ase1_pdp, server requirements. Dev/test deps separated only in file-uploader-bot, fitstars, asmt_ase1_pdp.
- Tooling gap: zero lint/format/type configuration across all 7 repos (candidate for RECOMMENDED platform standard: ruff + mypy + pytest config in pyproject.toml).
- AI-assisted workflow evidence: `docs/superpowers/specs|plans/YYYY-MM-DD-*` in file-uploader-bot, fitstars, asmt_ase1_pdp; numbered Copilot prompts in flight-search-bot; `PROMPT.md` phased approval prompt in Cooking_course; `CLAUDE.md` in fuel-weather-bot (generic Karpathy-style behavioral guidelines + EXAMPLES.md), fitstars and Cooking_course (project hard rules, Russian replies/English code); `CONTEXT.md` domain glossary with `_Avoid_:` in file-uploader-bot, fitstars, asmt_ase1_pdp.
- Doc drift present: fitstars DEPLOY.md and CLAUDE.md out of date vs workflow/tests; file-uploader-bot CONTEXT.md claims chat restriction not in code.
- Evolution: Cooking_course (2026-11-07) -> fitstars (same scraper/server design, later hardened: secure cookies, CSRF, SQLite throttling, SHA deploy with rollback). Good evidence of "intentional improvement" vs older copy.
- Temporary hacks vs intent: fuel-weather-bot compat shims and file-uploader-bot download-fallback fix chain are temporary; fitstars deploy script, asmt gateway fault isolation, geo provider ABC are intentional architecture.
