# Personal Engineering Platform

A set of standards, Claude Code Skills, templates and scripts for building and operating small Python services and Telegram bots on one shared VPS (or standalone). Everything is derived from the owner's existing repositories. Where no repository gave evidence, the standard says so.

## What is inside

- **11 standards** in [`standards/`](standards/README.md): architecture, Python, testing, database, Docker, infrastructure, CI/CD, security, internationalization, Telegram bots, documentation. See [docs/standards-catalog.md](docs/standards-catalog.md).
- **13 Skills** in [`skills/`](skills/): see [docs/skill-catalog.md](docs/skill-catalog.md).
- **Templates** in [`templates/`](templates/): Python service, Telegram bot, Docker Compose, GitHub Actions, three-document docs set.
- **Scripts** in [`scripts/`](scripts/): scaffold, validate, lint, test, validate-docs, install-skills.
- **Research** in [`research/`](research/repository-inventory.md): inventory, cross-repository analysis, [decisions and rationale](research/decisions-and-rationale.md).

## Quick start

```bash
# 1. Check the platform itself
scripts/validate.sh && scripts/lint.sh && scripts/test.sh

# 2. Install the Skills (symlinks; never overwrites)
scripts/install-skills.sh --dry-run
scripts/install-skills.sh                       # to ~/.claude/skills/
scripts/install-skills.sh --project ~/code/app  # to ~/code/app/.claude/skills/

# 3. Create a project
scripts/scaffold.sh python-service ~/code/my-api --name my-api --db --public --domain api.example.com
cd ~/code/my-api && uv lock && uv sync && ./scripts/check.sh
```

Or open Claude Code and say "start a new Telegram bot with PostgreSQL". The `project-bootstrap` Skill asks a few questions and drives the rest.

## Requirements

bash, python3 with PyYAML, perl, git. For generated projects: uv, Docker. Optional: shellcheck, yq.

## Rules you should know

1. Order of authority: security, mandatory, project-specific, recommended, optional (`standards/README.md`).
2. Source repositories are read-only. Skills never edit other apps' files on the VPS.
3. The documents standard is an **ASD-STE100-inspired subset** with automatic checks. It is **not** a claim of compliance (decision D-64).
4. Frontend conventions are out of scope (D-74).

More: [usage guide](docs/usage-guide.md), [architecture](docs/architecture.md), [scenarios](docs/scenarios.md), [decision log](docs/decision-log.md).

## Start a new project from a `spec.md` and an empty git repository

Assumption: the platform is cloned at `~/code/miveralta-skills` and the empty repository is at `~/code/my-app`. Adjust both paths.

1. Install the Skills once: `~/code/miveralta-skills/scripts/install-skills.sh`.
2. Put `spec.md` in the empty repository. Do not commit it yet.
3. Scaffold into the repository. The scaffold refuses a non-empty target, and `.git` counts. Scaffold into a temporary directory, then copy:

   ```bash
   P=~/code/miveralta-skills
   bash $P/scripts/scaffold.sh python-service /tmp/my-app --name my-app --description "One line" [--db] [--public --domain app.example.com]
   # use telegram-bot instead of python-service for a bot
   rsync -a --ignore-existing /tmp/my-app/ ~/code/my-app/ && rm -rf /tmp/my-app
   ```

4. Install dependencies and run the checks: `cd ~/code/my-app && uv lock && uv sync && ./scripts/check.sh`.
5. Open Claude Code in `~/code/my-app` and say: "Read spec.md and implement it following CLAUDE.md. Start with a plan." The `python-development`, `postgres-integration` and `telegram-bot-development` Skills apply by topic.
6. Fill in `docs/` (user guide, deployment guide, contribution guide). Run `~/code/miveralta-skills/scripts/validate-docs.sh ~/code/my-app`.
7. Commit: `git add -A && git commit -m "feat: scaffold my-app"`. Set the GitHub secrets listed in `.github/` and `config/infrastructure.example.yaml` before the first push to `main`, because `main` deploys.

Shortcut: open Claude Code in the platform repository and say "bootstrap a new project from ~/code/my-app/spec.md". The `project-bootstrap` Skill asks the questions and runs these steps.
