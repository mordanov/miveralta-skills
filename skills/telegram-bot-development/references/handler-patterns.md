# Bot handler patterns (PTB 21.x)

Illustrative. Rules: `<platform>/standards/telegram-bots.md`.

## Feature module
```python
# app/handlers/status.py
from telegram.ext import Application, CommandHandler, CallbackQueryHandler
from app.handlers.access import allowed_only

@allowed_only
async def status(update, context): ...

@allowed_only
async def on_lang(update, context):
    query = update.callback_query
    await query.answer()                       # first
    lang = query.data.split(":", 1)[1]
    if lang not in {"en", "ru"}:               # whitelist
        return
    ...

def register(application: Application) -> None:
    application.add_handler(CommandHandler("status", status))
    application.add_handler(CallbackQueryHandler(on_lang, pattern=r"^lang:[a-z]{2}$"))
```

## Fail-closed access decorator
```python
def allowed_only(fn):
    async def wrapper(update, context):
        allowed = context.application.bot_data["allowed_user_ids"]   # from Settings
        user = update.effective_user
        if not allowed or user is None or user.id not in allowed:    # empty = deny all
            return
        return await fn(update, context)
    return wrapper
```

## Global error handler
```python
async def on_error(update, context):
    logger.exception("handler failed", exc_info=context.error, extra={"update": getattr(update, "update_id", None)})
    if update and getattr(update, "effective_message", None):
        await update.effective_message.reply_text("Something went wrong. Try again later.")
# application.add_error_handler(on_error)
```

## Heartbeat
A `JobQueue.run_repeating` job writes a timestamp to `TELEGRAM_HEALTH_FILE` (atomic write). The container healthcheck passes when the file is newer than a set age.

## Test
```python
async def test_status_denies_unknown_user(mocker):
    update = mocker.AsyncMock(); update.effective_user.id = 999
    context = mocker.Mock(); context.application.bot_data = {"allowed_user_ids": {1}}
    await status(update, context)
    update.effective_message.reply_text.assert_not_called()
```
