"""Real PostgreSQL only (D-12). Set TEST_DATABASE_URL to a database whose name ends with _test."""

import asyncio
import os

import pytest
from alembic import command
from alembic.config import Config

from app import db
from app.config import get_settings

URL = os.environ.get("TEST_DATABASE_URL", "")

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not URL.rsplit("/", 1)[-1].endswith("_test"),
        reason="TEST_DATABASE_URL is unset or its database name does not end with _test",
    ),
]


async def test_language_roundtrip(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", URL)
    get_settings.cache_clear()
    db.get_engine.cache_clear()
    db.get_sessionmaker.cache_clear()
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", URL.replace("%", "%%"))
    await asyncio.to_thread(command.upgrade, cfg, "head")
    await asyncio.to_thread(command.check, cfg)  # model drift check (D-14)
    try:
        assert await db.get_language(42) is None
        await db.set_language(42, "ru")
        await db.set_language(42, "en")
        assert await db.get_language(42) == "en"
    finally:
        await db.dispose()
        await asyncio.to_thread(command.downgrade, cfg, "base")
