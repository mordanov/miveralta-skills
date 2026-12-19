# i18n patterns

Rules: `<platform>/standards/internationalization.md` (D-50 to D-52).

## Helper
```python
# app/i18n.py
import json
from functools import lru_cache
from pathlib import Path

DEFAULT = "en"
_DIR = Path(__file__).parent / "locales"

@lru_cache
def _load(lang: str) -> dict[str, str]:
    path = _DIR / f"{lang}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

def t(key: str, lang: str = DEFAULT, **params: object) -> str:
    text = _load(lang).get(key) or _load(DEFAULT).get(key) or key
    return text.format(**params)
```

## Key parity test
```python
import json, re
from pathlib import Path

LOCALES = Path("app/locales")
PLACEHOLDER = re.compile(r"\{(\w+)\}")

def _load(p): return json.loads(p.read_text(encoding="utf-8"))

def test_locale_keys_and_placeholders_match_en():
    base = _load(LOCALES / "en.json")
    for path in LOCALES.glob("*.json"):
        data = _load(path)
        assert data.keys() == base.keys(), f"{path.name}: key mismatch"
        for k, v in data.items():
            assert set(PLACEHOLDER.findall(v)) == set(PLACEHOLDER.findall(base[k])), f"{path.name}:{k}"
```

## Add-a-language checklist
1. Copy `en.json` to `<lang>.json`; translate values only.
2. Add the language to the supported list in settings.
3. Run the parity test.
4. Update `docs/user-guide.md` (supported languages).
