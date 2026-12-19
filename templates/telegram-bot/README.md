# __APP_NAME__

__DESCRIPTION__

Telegram bot (python-telegram-bot 21.6, polling). Run `./scripts/check.sh` to run all checks.

## Quick start

```bash
cp .env.example .env        # set TELEGRAM_BOT_TOKEN and ALLOWED_USER_IDS
uv sync
uv run python -m app.main
```

An empty `ALLOWED_USER_IDS` denies every user. Run only one instance per bot token.

## Documentation

- `docs/user-guide.md` - how to use the bot
- `docs/deployment-administration-guide.md` - how to deploy and operate it
- `docs/contribution-guide.md` - how to change it
- `CLAUDE.md` - rules for AI assistants and developers
