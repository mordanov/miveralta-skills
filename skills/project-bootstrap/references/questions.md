# Bootstrap questions

Ask all unknown items in one message. Offer the default; accept "default" as an answer. Skip any question the user already answered.

| # | Question | Options | Default | Maps to |
|---|---|---|---|---|
| 1 | What type of app? | `python-service` (API/web service), `telegram-bot` | none, required | scaffold template |
| 2 | App name? | kebab-case, for example `family-budget` | none, required | `--name` |
| 3 | Target directory? | path | `./<name>` | scaffold target |
| 4 | Deployment mode? | `shared VPS` (infra repo runs the image), `standalone` (own compose) | shared VPS; decide from signals (see SKILL.md) and ask only if they conflict | D-30; decides `vps-deployment` and the deploy job |
| 5 | Does it need PostgreSQL? | yes / no | no | `--db`, `postgres-integration` |
| 6 | Is it public on HTTPS? If yes, which domain? | yes + domain / no | no | `--public --domain`, `nginx-integration` |
| 7 | User-facing text in more than one language? | yes (list languages) / no | no | `internationalization` |
| 8 | Background worker or scheduled jobs? | yes / no | no | extra compose service |
| 9 | Python version? | 3.12, 3.13 | 3.12 | `--python` |
| 10 | One-line description? | text | `TODO describe <name>` | `--description` |

Notes:
- Question 6 is skipped for standalone local-only apps.
- For a bot, question 6 is normally "no" (polling needs no inbound port, D-53). Webhook is an untested assumption (D-54): ask before enabling.
- Never ask for secret values. Ask only for names or where they will be stored.
