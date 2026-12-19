"""Language choice. callback_data is `lang:<code>`: pattern match plus whitelist (D-58)."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from app import preferences
from app.access import allowed_only
from app.config import get_settings
from app.i18n import SUPPORTED, t
from app.types import App

PATTERN = r"^lang:[a-z]{2}$"


@allowed_only
async def language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user, message = update.effective_user, update.effective_message
    if user is None or message is None:
        return
    lang = await preferences.get_language(user.id, get_settings().default_language)
    rows = [
        [InlineKeyboardButton(t(f"language.name.{c}", lang), callback_data=f"lang:{c}")]
        for c in SUPPORTED
    ]
    keyboard = InlineKeyboardMarkup(rows)
    await message.reply_text(t("language.prompt", lang), reply_markup=keyboard)


@allowed_only
async def choose_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query, user = update.callback_query, update.effective_user
    if query is None or user is None:
        return
    await query.answer()  # answer first (D-58)
    code = (query.data or "").removeprefix("lang:")
    if code not in SUPPORTED:
        return
    await preferences.set_language(user.id, code)
    await query.edit_message_text(t("language.changed", code))


def register(application: App) -> None:
    application.add_handler(CommandHandler("language", language))
    application.add_handler(CallbackQueryHandler(choose_language, pattern=PATTERN))
