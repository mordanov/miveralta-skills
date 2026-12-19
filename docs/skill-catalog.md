# Skill catalog

Install with `scripts/install-skills.sh`. The `name` is the directory name in `skills/`.

| Skill | Use it to | Hands off to |
|---|---|---|
| `project-discovery` | Inspect an existing repository (read-only) and report stack, layout, AI instructions, Docker, CI and gaps. | none |
| `project-bootstrap` | Create a new Python service or Telegram bot from the templates. Asks only essential questions. | all other Skills as needed |
| `python-development` | Write Python 3.12 code with uv, ruff, mypy, layered `app/`, pydantic-settings, JSON logging. | none |
| `testing` | Design pytest tests, real PostgreSQL, migration and contract tests. | none |
| `postgres-integration` | Add optional PostgreSQL: SQLAlchemy async, Alembic, one DB and role per app, backup and restore. | none |
| `docker-infrastructure` | Write and review Dockerfile and compose files. | none |
| `nginx-integration` | Expose an app through the shared nginx and TLS. | none |
| `cicd-setup` | Set up the single `ci-cd.yml` workflow with gated deploy. | `vps-deployment` |
| `vps-deployment` | Onboard and deploy an app on the shared VPS. Reads `config/infrastructure.yaml`. | `nginx-integration`, `docker-infrastructure` |
| `telegram-bot-development` | Build Telegram bots (python-telegram-bot, polling). | `python-development`, `testing`, `postgres-integration`, `internationalization` |
| `internationalization` | Add optional multi-language support with a key-parity test. | none |
| `technical-documentation` | Write the three documents per app with the ownership matrix and glossary. | none |
| `standards-code-review` | Review a diff, branch or repository against the standards. | the topic Skills, for fixes |

## Naming

The mission asked for a `code-review` Skill. Claude Code has a built-in `code-review`. The platform Skill is `standards-code-review` to avoid a clash (D-71). The two work together: the built-in one finds bugs; this one checks standards.

## Conflicts at install time

`install-skills.sh` never overwrites. If `~/.claude/skills/<name>` exists and is not the platform link, the script prints `CONFLICT`, leaves it, and exits with code 1. Rename or remove the existing entry yourself, then run the script again.

## Adding a Skill

1. Create `skills/<name>/SKILL.md` with `name` and `description` frontmatter. The description says what the Skill does and when to use it. Maximum 1024 characters.
2. Put detail in `references/`.
3. Add the Hand-offs line. Keep the graph acyclic.
4. Add the Skill to this table and to `EXPECTED_SKILLS` in `scripts/lib/validate_platform.py`.
5. Run `scripts/validate.sh`.
