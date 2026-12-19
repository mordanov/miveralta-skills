---
name: telegram-bot-development
description: Builds and maintains Telegram bots on the platform conventions - python-telegram-bot 21.x in polling mode as default (aiogram 3 as documented alternative, webhook as an untested assumption), one handlers module per feature with register(), callback_data prefix:value, fail-closed allow-list, global error handler, state in database or volume, JobQueue scheduling, heartbeat health, bot tests with AsyncMock. Use when the user says "add a bot command", "new telegram bot", "bot ignores users", "restrict the bot", "schedule a message", or "bot handler errors".
---

# telegram-bot-development

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Rules: `<platform>/standards/telegram-bots.md`. Template: `<platform>/templates/telegram-bot/`. Handler patterns: `references/handler-patterns.md`.

## When to use
- Creating or changing bot code, commands, buttons, schedules, access control or bot deployment.

## When NOT to use
- Plain web APIs with no Telegram code.

## Inputs to collect
- Framework (default PTB), commands list, who may use the bot (allow-list of user ids), state needs, PostgreSQL?, languages?, scheduled jobs?

## Procedure
1. Framework (D-53): python-telegram-bot, minor version pinned (currently 21.6), polling. Choose aiogram 3 only if finite-state dialogs or middleware are central; record the choice in `docs/decision-log.md`. Webhook is optional and has no tested implementation in the source projects (D-54): ask before using; if used, HTTPS behind the shared nginx with a secret-token header check and one process.
2. Structure (D-55): `app/main.py` wiring only; `config.py`; `handlers/<feature>.py` each with `register(application)`; `services/`; `db.py` only if used; `i18n.py` + `locales/` only if i18n is on. Register commands with `set_my_commands` in `post_init`.
3. Access control fails closed (D-57): empty allow-list means deny all; one decorator or middleware checks before every handler.
4. Global error handler via `add_error_handler`: log with context, send a generic message, never exception text (D-56, D-09).
5. `callback_data` as `<prefix>:<value>`, at most 64 bytes, matched by `pattern` regex, value whitelisted, `query.answer()` first (D-58).
6. State in the database or a volume file, written atomically; prefer command arguments and inline buttons to dialogs; `JobQueue` for schedules (D-59).
7. Token: `TELEGRAM_BOT_TOKEN` (shared infra: `<APP>_TELEGRAM_BOT_TOKEN`). One polling process per token. Heartbeat file written by a repeating job drives the healthcheck (D-60, D-25).
8. Async only: no blocking calls in handlers (D-10). Use `AIORateLimiter` for bulk sends (D-61, recommendation).
9. Tests: call handlers directly with `AsyncMock` `Update` and `Bot`; never the network (D-61).

## Decision points
- PostgreSQL: use the database skill rules; bots follow the same no-startup-DDL rule (D-17).
- i18n: only when requested; see hand-offs.
- Public HTTPS is normally not needed for polling bots.

## Rules that matter most
- D-56, D-57, D-58, D-60 are mandatory. Never log the token. Never run two pollers.

## Validation
```
uv run pytest -m unit
uv run ruff check . && uv run mypy .
<platform>/scripts/validate.sh <project>
```

## Hand-offs
Hand-offs: python-development, testing, postgres-integration, internationalization.
