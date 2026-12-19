"""Allow-list check before every handler. An empty allow-list denies everyone (D-57)."""

from collections.abc import Callable, Coroutine
from functools import wraps
from typing import Any

from telegram import Update
from telegram.ext import ContextTypes

from app.config import get_settings
from app.logging import get_logger

log = get_logger(__name__)
Handler = Callable[[Update, ContextTypes.DEFAULT_TYPE], Coroutine[Any, Any, None]]


def allowed_only(handler: Handler) -> Handler:
    @wraps(handler)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        user = update.effective_user
        if user is None or user.id not in get_settings().allowed_user_ids:
            log.warning("access denied", extra={"user_id": user.id if user else None})
            return
        await handler(update, context)

    return wrapper
