"""Async SQLAlchemy access. Schema changes go through Alembic only (D-17)."""

from functools import lru_cache

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import get_settings
from app.models import UserSetting


def _url() -> str:
    url = get_settings().database_url
    if url is None:
        raise RuntimeError("DATABASE_URL is not set")
    return url.get_secret_value()


@lru_cache
def get_engine() -> AsyncEngine:
    return create_async_engine(_url(), pool_pre_ping=True)


@lru_cache
def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(get_engine(), expire_on_commit=False)


async def get_language(user_id: int) -> str | None:
    async with get_sessionmaker()() as session:
        row = await session.get(UserSetting, user_id)
        return row.language if row else None


async def set_language(user_id: int, language: str) -> None:
    stmt = insert(UserSetting).values(user_id=user_id, language=language)
    stmt = stmt.on_conflict_do_update(index_elements=["user_id"], set_={"language": language})
    async with get_sessionmaker()() as session:
        await session.execute(stmt)
        await session.commit()


async def dispose() -> None:
    if get_engine.cache_info().currsize:
        await get_engine().dispose()
