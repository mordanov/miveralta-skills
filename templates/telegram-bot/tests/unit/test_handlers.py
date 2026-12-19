from collections.abc import Callable
from unittest.mock import AsyncMock, MagicMock

import pytest

from app import preferences
from app.errors import error_handler
from app.handlers.language import choose_language, language
from app.handlers.start import start

pytestmark = pytest.mark.unit


async def test_start_greets_in_default_language(make_update: Callable[..., MagicMock]) -> None:
    update = make_update()
    await start(update, MagicMock())
    assert "Ann" in update.effective_message.reply_text.await_args.args[0]


async def test_language_shows_keyboard(make_update: Callable[..., MagicMock]) -> None:
    update = make_update()
    await language(update, MagicMock())
    markup = update.effective_message.reply_text.await_args.kwargs["reply_markup"]
    data = [b.callback_data for row in markup.inline_keyboard for b in row]
    assert data == ["lang:en", "lang:ru"]


async def test_choose_language_answers_first_and_saves(
    make_update: Callable[..., MagicMock],
) -> None:
    update = make_update(data="lang:ru")
    await choose_language(update, MagicMock())
    update.callback_query.answer.assert_awaited_once()
    assert await preferences.get_language(1, "en") == "ru"


async def test_choose_language_rejects_unknown_code(make_update: Callable[..., MagicMock]) -> None:
    update = make_update(data="lang:zz")
    await choose_language(update, MagicMock())
    update.callback_query.answer.assert_awaited_once()
    assert await preferences.get_language(1, "en") == "en"


async def test_error_handler_hides_exception_text() -> None:
    from telegram import Update

    update = MagicMock(spec=Update)
    update.effective_message.reply_text = AsyncMock()
    context = MagicMock()
    context.error = RuntimeError("secret internals")
    await error_handler(update, context)
    sent = update.effective_message.reply_text.await_args.args[0]
    assert "secret internals" not in sent
