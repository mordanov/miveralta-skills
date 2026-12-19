---
name: internationalization
description: Adds optional multi-language support to a platform app - no hard-coded user-facing strings, default language en, fallback chain, locales/LANG.json with a t(key, lang, **params) helper in Python, react-i18next on web frontends, error codes from the backend, dotted key names, locale-aware dates and numbers, and a test that fails when keys differ between languages. Use when the user says "add translations", "support Russian", "add a language", "hard-coded strings", "i18n", or "key parity test".
---

# internationalization

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Rules: `<platform>/standards/internationalization.md`. Examples: `references/i18n-patterns.md`.

## When to use
- The app must show text in more than one language, or an existing i18n setup needs a new language or a consistency fix.

## When NOT to use
- Single-language apps. i18n is optional (D-50): do not add it unasked. Documentation language is English regardless.

## Inputs to collect
- Languages to support (default list: `en` first), where text appears (bot, web, email), where the user language is stored, existing locale files.

## Procedure
1. Default language `en`. Fallback chain: user preference, detected language, default (D-50).
2. Python side (bots, emails): files `locales/<lang>.json` and a helper `t(key, lang, **params)` in `app/i18n.py`. A missing key falls back to `en`, then returns the key and logs a warning.
3. Web frontends: `react-i18next` with `locales/<lang>.json`. Frontend conventions beyond integration points are out of scope (D-74).
4. Backend APIs return stable error codes, never translated text (D-09). The client maps codes to text.
5. Keys: dotted, lowercase, by feature: `feature.screen.element`. Plurals use library suffixes (`_one`, `_other`). Dates, numbers and currency use locale-aware formatting (`Intl` in JS, `babel` in Python) (D-52; recommendation without repo precedent).
6. Store the user language in the database when a database exists; otherwise in a small state file written atomically.
7. Replace hard-coded strings feature by feature. Do not translate log messages or error codes.
8. Add the parity test (see `references/i18n-patterns.md`): every language file has exactly the same key set as `en`, and placeholders match (D-51).
9. Document how to add a language in `docs/contribution-guide.md` (the owner document for that topic).

## Decision points
- Machine-translated text: mark it for human review; do not claim it is verified.
- Right-to-left or complex plural languages: need library support; ask before starting.

## Rules that matter most
- D-50, D-51 mandatory when i18n is on. A parity test must exist and run in CI.

## Validation
```
uv run pytest tests/unit/test_locales.py
<platform>/scripts/validate.sh <project>
```

## Hand-offs
Hand-offs: none (leaf skill).
