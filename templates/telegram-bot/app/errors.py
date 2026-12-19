"""Global error handler: log the exception, send a generic text only (D-09, D-56)."""

from telegram import Update
from telegram.ext import ContextTypes

from app.config import get_settings
from app.i18n import t
from app.logging import get_logger

log = get_logger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.error("unhandled error in handler", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message is not None:
        try:
            await update.effective_message.reply_text(
                t("error.generic", get_settings().default_language)
            )
        except Exception:
            log.exception("could not send the error message")
