# Internationalization standard

## 1. Purpose

Keep multi-language support simple and consistent when a project needs it, and keep it out of projects that do not.

## 2. Scope

i18n is optional (D-50). Rules here apply only to projects that enable it. Web frontends are covered only at the integration point (D-74): locale files, key parity and error codes. API error design is owned by `standards/architecture.md` (`ARCH-M04`). Bot text helpers are used by `standards/telegram-bots.md`.

## 3. Mandatory requirements

All rules in this section apply **when i18n is enabled**.

- `I18N-M01 [D-50]` User-facing strings MUST NOT be hard-coded. Every text MUST come from a locale file.
- `I18N-M02 [D-50]` The default language MUST be `en`. The fallback chain MUST be: user preference, then detected language, then default.
- `I18N-M03 [D-51]` Web frontends MUST use `react-i18next` with locale files `locales/<lang>.json`.
- `I18N-M04 [D-51]` A test MUST fail when keys differ between languages (key-parity test).
- `I18N-M05 [D-09]` Backends MUST return error codes and MUST NOT return translated text. See `ARCH-M04`.
- `I18N-M06 [D-51]` Python-side text (bots, emails) MUST use `locales/<lang>.json` with a helper `t(key, lang, **params)`.

## 4. Recommended practices

- `I18N-R01 [D-52]` Keys SHOULD be dotted, lowercase and grouped by feature: `feature.screen.element`.
- `I18N-R02 [D-52]` Plurals SHOULD use library plural suffixes (`_one`, `_other`).
- `I18N-R03 [D-52]` Dates, numbers and currency SHOULD use locale-aware formatting (`Intl` in JavaScript, `babel` in Python).
- `I18N-R04 [D-52]` The user language SHOULD be stored in the database.
- `I18N-R05 [D-52]` A project SHOULD keep a checklist for adding a language (solfeo-exercises style).

Note: D-52 has no repo precedent for plural and currency rules. Treat `I18N-R02` and `I18N-R03` as recommendations without evidence from the repos.

## 5. Optional practices

- `I18N-O01 [D-50]` A project MAY skip i18n completely. Then no rule in section 3 applies.
- `I18N-O02 [D-51]` A bot MAY use a small dictionary helper instead of a library (flight-search-bot, fuel-weather-bot style).
- `I18N-O03 [D-50]` A project MAY ship one language only and still use locale files to allow later growth.

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| Hard-coded Russian strings | news-site, family-kitchen-recipes | Locale files (`I18N-M01`). |
| Hand-rolled dictionaries on the web | budget-site, google-timeline, poetry-site | `react-i18next`. |
| Custom i18n context | math-racers | `react-i18next`. |
| Translated strings in API errors | ideal-city-finder | Error codes. |
| Locale files that drift apart | not observed; guarded by tests in solfeo-exercises and family-archive | Key-parity test. |

## 7. Implementation examples

Python helper:

```python
import json
from functools import lru_cache
from pathlib import Path

DEFAULT_LANG = "en"
LOCALES = Path(__file__).parent / "locales"


@lru_cache
def _load(lang: str) -> dict[str, str]:
    path = LOCALES / f"{lang}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def t(key: str, lang: str | None = None, **params: object) -> str:
    text = _load(lang or DEFAULT_LANG).get(key) or _load(DEFAULT_LANG).get(key) or key
    return text.format(**params)
```

Locale files (`locales/en.json`, `locales/es.json`):

```json
{ "settings.language.saved": "Language saved: {name}",
  "errors.generic": "Something went wrong. Try again." }
```

Key-parity test (Python):

```python
def test_locale_keys_match():
    en = set(json.loads((LOCALES / "en.json").read_text()))
    for path in LOCALES.glob("*.json"):
        assert set(json.loads(path.read_text())) == en, path.name
```

Web (react-i18next), key-parity test in the frontend test suite follows the same idea.

```ts
i18n.use(initReactI18next).init({ lng: "en", fallbackLng: "en", resources });
```

Error code in the client:

```ts
const message = t(`errors.${response.error.toLowerCase()}`);
```

## 8. Validation requirements

- The key-parity test passes in CI (`I18N-M04`).
- `ls locales/` shows `en.json` and each supported language (`I18N-M02`).
- `grep -rnP '[\x{0400}-\x{04FF}]' app/ src/ --include='*.py' --include='*.ts' --include='*.tsx'` finds no hard-coded Cyrillic text outside locale files (`I18N-M01`). Adapt the character range to other scripts.
- `grep -rn "return.*_(" app/api/` shows no translated string in API responses (`I18N-M05`). Review result manually.
- Missing-key fallback test: `t("missing.key", "es")` returns the key (`I18N-M06`).

## 9. Source references

- solfeo-exercises: `locales.test.ts`, `docs/developer/adding-a-language.md` (ru, en, es)
- family-archive: RU/EN, key-parity test
- math-racers: i18n context
- flight-search-bot, fuel-weather-bot: `i18n.py` dictionary helper
- budget-site, google-timeline, poetry-site: hand-rolled dictionaries
- news-site, family-kitchen-recipes: hard-coded Russian text
- ideal-city-finder: translated API errors
- Decisions: D-09, D-50, D-51, D-52, D-74
