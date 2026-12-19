"""Real PostgreSQL only (D-12). Set TEST_DATABASE_URL to a database whose name ends with _test."""

import asyncio
import os

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.models import Note

URL = os.environ.get("TEST_DATABASE_URL", "")

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not URL.rsplit("/", 1)[-1].endswith("_test"),
        reason="TEST_DATABASE_URL is unset or its database name does not end with _test",
    ),
]


async def test_migrations_and_roundtrip() -> None:
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", URL.replace("%", "%%"))
    await asyncio.to_thread(command.upgrade, cfg, "head")
    await asyncio.to_thread(command.check, cfg)  # model drift check (D-14)

    engine = create_async_engine(URL)
    try:
        async with AsyncSession(engine) as session:
            session.add(Note(text="hello"))
            await session.commit()
            notes = (await session.scalars(select(Note))).all()
            assert any(n.text == "hello" for n in notes)
    finally:
        await engine.dispose()
        await asyncio.to_thread(command.downgrade, cfg, "base")
