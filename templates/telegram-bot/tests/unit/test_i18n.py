import json
from pathlib import Path

import pytest

from app.i18n import SUPPORTED, t

pytestmark = pytest.mark.unit
LOCALES = Path(__file__).parents[2] / "app" / "locales"


def test_all_languages_have_the_same_keys() -> None:
    keys = {
        lang: set(json.loads((LOCALES / f"{lang}.json").read_text("utf-8"))) for lang in SUPPORTED
    }
    assert len({frozenset(k) for k in keys.values()}) == 1


def test_params_and_fallback() -> None:
    assert "Ann" in t("start.greeting", "ru", name="Ann")
    assert t("start.greeting", "xx", name="Ann") == t("start.greeting", "en", name="Ann")
    assert t("no.such.key", "en") == "no.such.key"
