"""Per-user language. Stored in PostgreSQL when the project has a database, else in memory."""

from app import db  # [db]
from app.config import get_settings  # [db]
# [db]
_memory: dict[int, str] = {}  # shortcut: lost on restart, add a database when it matters (D-59)


async def get_language(user_id: int, default: str) -> str:
    if get_settings().database_url is not None:  # [db]
        return await db.get_language(user_id) or default  # [db]
    return _memory.get(user_id, default)


async def set_language(user_id: int, lang: str) -> None:
    if get_settings().database_url is not None:  # [db]
        await db.set_language(user_id, lang)  # [db]
        return  # [db]
    _memory[user_id] = lang
