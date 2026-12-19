# Telegram bots standard

## 1. Purpose

Build small, restart-safe Telegram bots that are closed by default and easy to test.

## 2. Scope

Applies to every Telegram bot. The default is python-telegram-bot (PTB) in polling mode. **No inspected repository uses webhooks** (D-54), so webhook content in this file is an assumption and not established practice. Docker health is in `standards/docker.md`. Secrets are in `standards/security.md`. Bot database rules are in `standards/database.md`. Test layout is in `standards/testing.md`.

## 3. Mandatory requirements

- `TG-M01 [D-55]` A bot MUST use the package `app/` with `main.py` (wiring only), `config.py`, `handlers/<feature>.py` (each exposing `register(application)`), `services/`, `db.py` (when used), `i18n.py` and `locales/`.
- `TG-M02 [D-55]` A bot MUST register its command list with `set_my_commands` in `post_init`.
- `TG-M03 [D-56]` A bot MUST register a global error handler (`add_error_handler`) that logs with context and sends a generic message. It MUST NOT show exception text to the user.
- `TG-M04 [D-57]` Access control MUST fail closed: an empty allow-list means deny all. The check MUST run in one decorator or middleware before every handler.
- `TG-M05 [D-58]` `callback_data` MUST use the form `<prefix>:<value>`, at most 64 bytes. It MUST be matched with a `pattern` regex, and the value MUST be checked against a whitelist. The handler MUST call `query.answer()` first.
- `TG-M06 [D-60]` The token variable MUST be `TELEGRAM_BOT_TOKEN` (in shared infra: `<APP>_TELEGRAM_BOT_TOKEN`).
- `TG-M07 [D-60]` Only one polling process MUST run per token.
- `TG-M08 [D-60]` Health MUST use a heartbeat file written by a repeating job. See `DOCKER-M07`.
- `TG-M09 [D-10]` Handlers MUST NOT run blocking I/O. See `ARCH-M05`.
- `TG-M10 [D-17]` A bot with a database MUST use Alembic. It MUST NOT create tables at startup. See `DB-M02`.

## 4. Recommended practices

- `TG-R01 [D-53]` The default framework SHOULD be python-telegram-bot, pinned to a minor version (currently 21.6), in polling mode.
- `TG-R02 [D-59]` State SHOULD live in the database or a volume file, never only in memory.
- `TG-R03 [D-59]` Bots SHOULD prefer command arguments and inline buttons over multi-step dialogs.
- `TG-R04 [D-59]` Schedules SHOULD use `JobQueue`.
- `TG-R05 [D-59]` State files SHOULD be written atomically (write a temp file, then `os.replace`).
- `TG-R06 [D-61]` Bot tests SHOULD mock `Update` and `Bot` with `AsyncMock`, never call the network, and test handlers directly.
- `TG-R07 [D-61]` Bulk sends SHOULD use PTB `AIORateLimiter`. Note: this has no repo precedent.

## 5. Optional practices

- `TG-O01 [D-53]` A bot with finite-state dialogs and middleware MAY use **aiogram 3** (movie-catalog uses FSM and `WhitelistMiddleware`). Assumption: aiogram is a better fit for FSM-heavy flows; only one repo shows this.
- `TG-O02 [D-54]` Webhook mode MAY be used. Assumption, not tested in any repo: HTTPS endpoint behind the shared nginx, a secret token header check (`X-Telegram-Bot-Api-Secret-Token`, see `SEC-M13`), and one process.
- `TG-O03 [D-59]` A bot MAY keep small state in a JSON file on a volume when it has no database.

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| No `add_error_handler` | all four PTB bots | `TG-M03`. |
| Empty allow-list means allow all | flight-search-bot | Deny all (`TG-M04`). |
| Documented chat restriction missing in code | file-uploader-bot | One access decorator. |
| `"Search failed: {e}"` to the user | file-uploader-bot | Generic message plus log. |
| All handlers in one 450-line file | flight-search-bot, file-uploader-bot | `handlers/<feature>.py`. |
| `lang_xx` callback data | flight-search-bot | `lang:xx` (`TG-M05`). |
| Sync `psycopg2` in async handlers | flight-search-bot | Async driver or `to_thread`. |
| `CREATE TABLE IF NOT EXISTS` at startup | flight-search-bot, file-uploader-bot, fuel-weather-bot | Alembic. |
| Non-atomic state file write | verdecora-bot | Atomic replace. |
| Token names `BOT_TOKEN`, `TELEGRAM_TOKEN` | various bots | `TELEGRAM_BOT_TOKEN`. |

## 7. Implementation examples

Skeleton (`app/main.py`):

```python
from telegram.ext import Application

from app.config import get_settings
from app.handlers import errors, start, weather


async def post_init(application: Application) -> None:
    await application.bot.set_my_commands([("start", "Start"), ("weather", "Weather")])


def main() -> None:
    settings = get_settings()
    application = (
        Application.builder()
        .token(settings.telegram_bot_token.get_secret_value())
        .post_init(post_init)
        .build()
    )
    for module in (start, weather):
        module.register(application)
    errors.register(application)
    application.run_polling()
```

Access decorator (fail closed):

```python
import functools


def allowed_only(handler):
    @functools.wraps(handler)
    async def wrapper(update, context):
        allowed = get_settings().allowed_chat_ids  # empty set means deny all
        if update.effective_chat is None or update.effective_chat.id not in allowed:
            return None
        return await handler(update, context)

    return wrapper
```

Error handler:

```python
import logging

logger = logging.getLogger(__name__)


async def on_error(update, context) -> None:
    logger.error("handler failed", exc_info=context.error, extra={"update": str(update)[:500]})
    if update is not None and getattr(update, "effective_chat", None):
        await context.bot.send_message(update.effective_chat.id, "Something went wrong.")


def register(application) -> None:
    application.add_error_handler(on_error)
```

Callback handling:

```python
application.add_handler(CallbackQueryHandler(on_lang, pattern=r"^lang:(en|es|ru)$"))

async def on_lang(update, context):
    query = update.callback_query
    await query.answer()
    lang = query.data.split(":", 1)[1]  # pattern already limits the value
```

Heartbeat job:

```python
async def heartbeat(context) -> None:
    Path("/tmp/heartbeat").touch()

application.job_queue.run_repeating(heartbeat, interval=60, first=0)
```

Handler test:

```python
async def test_start_replies():
    update = AsyncMock()
    await start.handle(update, AsyncMock())
    update.message.reply_text.assert_awaited_once()
```

## 8. Validation requirements

- `grep -rn "add_error_handler" app/` finds a hit (`TG-M03`).
- `grep -rn "set_my_commands" app/` finds a hit in `post_init` (`TG-M02`).
- A test shows an empty allow-list denies all users (`TG-M04`).
- `grep -rn "callback_data" app/` shows `prefix:value` form and a `pattern=` for each handler (`TG-M05`).
- `grep -rn "BOT_TOKEN\|TELEGRAM_TOKEN" . --include='*.py' --include='*.yml' --include='.env.example'` shows only `TELEGRAM_BOT_TOKEN` (`TG-M06`).
- `docker compose ps` shows the bot `healthy` through the heartbeat check (`TG-M08`).
- `grep -rn "create_all\|CREATE TABLE IF NOT EXISTS" app/` returns nothing (`TG-M10`).
- `uv run pytest tests/unit` runs with no network access (`TG-R06`).

## 9. Source references

- file-uploader-bot, flight-search-bot, fuel-weather-bot, verdecora-bot: PTB 21.6 polling bots, `AsyncMock` tests (verdecora-bot, file-uploader-bot)
- fuel-weather-bot: `handlers/` package, `bot.py`, `i18n.py`, 24 commands, `lang:xx` callbacks
- movie-catalog: aiogram 3.7, FSM, `WhitelistMiddleware`
- solfeo-exercises: `TELEGRAM_HEALTH_FILE`, single poller rule
- Evidence: `research/evidence/group2-bots.md` (no `add_error_handler`, no webhook)
- Decisions: D-10, D-17, D-53, D-54, D-55, D-56, D-57, D-58, D-59, D-60, D-61
