# Detection checklist

Run read-only commands only (`ls`, `git ls-files`, `grep -l`, `head`). Do not open real env files.

## Files to look for

| Area | Look for | Standard to apply |
|---|---|---|
| AI instructions | `CLAUDE.md`, `AGENTS.md`, `.claude/`, `.specify/`, `specs/`, `.github/instructions/` | `<platform>/standards/README.md`, `documentation.md` |
| Python | `pyproject.toml`, `uv.lock`, `poetry.lock`, `requirements*.txt`, `.python-version`, `ruff.toml`, `mypy.ini` | `python.md` |
| Tests | `tests/`, `conftest.py`, pytest section in `pyproject.toml` | `testing.md` |
| Database | `alembic.ini`, `migrations/`, `alembic/`, `sqlalchemy`/`asyncpg`/`psycopg` in deps, `CREATE TABLE` in code | `database.md` |
| Docker | `Dockerfile*`, `docker-compose*.yml`, `.dockerignore`, `deploy/` | `docker.md` |
| Nginx | `nginx*.conf`, `deploy/web-folders/`, `sites.yaml` snippets | `infrastructure.md` |
| CI/CD | `.github/workflows/*.yml`, `.github/scripts/` | `cicd.md` |
| Secrets | `.env.example` (read), tracked `.env*`, `*.pem`, `credentials.json` (check with `git ls-files` only) | `security.md` |
| i18n | `locales/`, `i18n`, `react-i18next`, `gettext`, `babel` | `internationalization.md` |
| Telegram bot | `telegram`, `aiogram` in deps, `handlers/`, `add_handler` | `telegram-bots.md` |
| Docs | `docs/`, `README.md`, `CONTEXT.md`, glossary | `documentation.md` |

## Consistency checks (report as findings)
- Python version differs between `pyproject.toml`, CI and Dockerfile (D-01).
- No lock file, or Docker does not install from the lock (D-02).
- Ruff or mypy configured but not run in CI (D-03).
- Deploy workflow does not depend on test job (D-37).
- Shared-VPS signals present (domain under the owner's domain, VPS or web-folders wording, owner remote) but no `.github/workflows/ci-cd.yml`, `.github/scripts/deploy-web.sh` or `deploy/web-folders/` (D-30, D-37). Report as High: the project was probably not scaffolded.
- Several images or services but the workflow builds or deploys only one (D-38).
- Migration command inside Docker `CMD` (D-19); startup DDL or `create_all` (D-17).
- Image runs as root, `--reload` in CMD, secrets with default values in compose (D-24, D-26).
- Secret-like files tracked by git (D-42).
- No `/health/live` or `/health/ready` (D-22).
- Bot without error handler or with empty allow-list meaning allow-all (D-56, D-57).
- Hard-coded user-facing strings while i18n files exist (D-50, D-51).
- Existing documents outside the three-document set (D-62).
