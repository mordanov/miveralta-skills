"""Dictionary based translations (D-50, D-51). Fallback chain: language, then en, then the key."""

import json
from functools import lru_cache
from pathlib import Path

SUPPORTED = ("en", "ru")
FALLBACK = "en"
_LOCALES = Path(__file__).parent / "locales"


@lru_cache
def _catalog(lang: str) -> dict[str, str]:
    data: dict[str, str] = json.loads((_LOCALES / f"{lang}.json").read_text(encoding="utf-8"))
    return data


def t(key: str, lang: str, **params: object) -> str:
    for code in (lang, FALLBACK):
        if code in SUPPORTED and key in _catalog(code):
            return _catalog(code)[key].format(**params)
    return key
