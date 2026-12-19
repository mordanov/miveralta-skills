"""Wiring only: build the application, register handlers, run polling (one poller per token)."""

from telegram import BotCommand
from telegram.ext import ApplicationBuilder

from app import health
from app.config import Settings, get_settings
from app.db import dispose  # [db]
from app.errors import error_handler
from app.handlers import language, start
from app.i18n import SUPPORTED, t
from app.logging import configure_logging, get_logger
from app.types import App

log = get_logger(__name__)


def _commands(lang: str) -> list[BotCommand]:
    return [BotCommand(c, t(f"cmd.{c}", lang)) for c in ("start", "language")]


async def _post_init(application: App) -> None:
    await application.bot.set_my_commands(_commands(get_settings().default_language))
    for lang in SUPPORTED:
        await application.bot.set_my_commands(_commands(lang), language_code=lang)


async def _post_shutdown(application: App) -> None:
    await dispose()  # [db]
    log.info("shutdown")


def build_application(settings: Settings) -> App:
    application = (
        ApplicationBuilder()
        .token(settings.telegram_bot_token.get_secret_value())
        .post_init(_post_init)
        .post_shutdown(_post_shutdown)
        .build()
    )
    start.register(application)
    language.register(application)
    health.register(application)
    application.add_error_handler(error_handler)
    if not settings.allowed_user_ids:
        log.warning("ALLOWED_USER_IDS is empty: the bot denies every user")
    return application


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)
    build_application(settings).run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
