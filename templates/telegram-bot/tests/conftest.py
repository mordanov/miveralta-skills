from collections.abc import Callable, Iterator
from unittest.mock import AsyncMock, MagicMock

import pytest

from app import preferences
from app.config import get_settings


@pytest.fixture(autouse=True)
def _env(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123456:test-token-not-real")
    monkeypatch.setenv("ALLOWED_USER_IDS", "1")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    get_settings.cache_clear()
    preferences._memory.clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def make_update() -> Callable[..., MagicMock]:
    """Build a fake Update. No network is used (D-61)."""

    def factory(user_id: int = 1, data: str | None = None) -> MagicMock:
        update = MagicMock()
        update.effective_user.id = user_id
        update.effective_user.first_name = "Ann"
        update.effective_message.reply_text = AsyncMock()
        if data is not None:
            update.callback_query.data = data
            update.callback_query.answer = AsyncMock()
            update.callback_query.edit_message_text = AsyncMock()
        return update

    return factory
