from collections.abc import Callable
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.access import allowed_only
from app.config import get_settings

pytestmark = pytest.mark.unit


async def test_allowed_user_reaches_handler(make_update: Callable[..., MagicMock]) -> None:
    inner = AsyncMock()
    await allowed_only(inner)(make_update(user_id=1), MagicMock())
    inner.assert_awaited_once()


async def test_unknown_user_is_denied(make_update: Callable[..., MagicMock]) -> None:
    inner = AsyncMock()
    await allowed_only(inner)(make_update(user_id=2), MagicMock())
    inner.assert_not_awaited()


async def test_empty_allowlist_denies_everyone(
    make_update: Callable[..., MagicMock], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ALLOWED_USER_IDS", "")
    get_settings.cache_clear()
    inner = AsyncMock()
    await allowed_only(inner)(make_update(user_id=1), MagicMock())
    inner.assert_not_awaited()
