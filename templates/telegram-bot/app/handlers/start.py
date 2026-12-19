from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from app import preferences
from app.access import allowed_only
from app.config import get_settings
from app.i18n import t
from app.types import App


@allowed_only
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user, message = update.effective_user, update.effective_message
    if user is None or message is None:
        return
    lang = await preferences.get_language(user.id, get_settings().default_language)
    await message.reply_text(t("start.greeting", lang, name=user.first_name))


def register(application: App) -> None:
    application.add_handler(CommandHandler("start", start))
