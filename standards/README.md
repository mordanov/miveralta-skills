# Standards

This directory holds the engineering standards of the Personal Engineering Platform. Each standard states what a project MUST do, SHOULD do and MAY do. Every rule cites a decision ID (`D-xx`) from `research/decisions-and-rationale.md`. If a standard disagrees with that file, that file wins and the standard is a defect.

## Standards hierarchy (D-72)

When two rules conflict, the rule with the lower number wins.

1. **Security and safety.** Rules in `standards/security.md`, and any rule that protects data or other applications (for example `DOCKER-M12`, `INFRA-M02`).
2. **Mandatory standards.** All `*-M*` rules in the 11 standards.
3. **Project-specific requirements.** Rules in the project `CLAUDE.md` and `docs/decision-log.md`.
4. **Recommended practices.** All `*-R*` rules.
5. **Optional practices.** All `*-O*` rules.

### Overrides and recorded exceptions (D-72)

- A project MAY override levels 4 and 5 without a record. It SHOULD note the choice in `CLAUDE.md`.
- A project MAY add rules at level 3.
- A project MUST NOT weaken level 1 or level 2 unless it records an exception in its `docs/decision-log.md`.
- A recorded exception has: date, rule ID, reason, scope, and a review date or the word `permanent`.
- An exception does not change the standard. It applies to one project only.
- Do not reverse a recorded decision without asking the owner (D-68).

Example exception entry:

```markdown
## 2026-03-02 Exception to DOCKER-M02

- Rule: DOCKER-M02 (non-root user)
- Reason: the image needs to bind port 80 for a legacy client.
- Scope: service `legacy-proxy` only.
- Review: 2026-09-01.
```

## The 11 standards

| Standard | ID prefix | Scope in one line |
|---|---|---|
| [architecture.md](architecture.md) | `ARCH` | Deployment modes, repository layout, API contract, health, async rules. |
| [python.md](python.md) | `PY` | Python version, dependencies with uv, ruff, mypy, settings, logging. |
| [testing.md](testing.md) | `TEST` | pytest layout, real PostgreSQL tests, coverage reporting, migration tests. |
| [database.md](database.md) | `DB` | PostgreSQL stack, Alembic migrations, per-app database, backup and restore. |
| [docker.md](docker.md) | `DOCKER` | Dockerfile rules, healthchecks, compose rules, safe Docker commands. |
| [infrastructure.md](infrastructure.md) | `INFRA` | Shared-VPS and standalone modes, nginx, TLS, VPS parameters, rollback, backups. |
| [cicd.md](cicd.md) | `CICD` | One workflow, quality gates, image tags, deploy job mechanics. |
| [security.md](security.md) | `SEC` | Secrets, passwords, JWT, CORS, uploads, webhooks, exposure of services. |
| [internationalization.md](internationalization.md) | `I18N` | Optional i18n: locale files, key parity, error codes, formatting. |
| [telegram-bots.md](telegram-bots.md) | `TG` | Bot framework, structure, access control, callbacks, error handler, state. |
| [documentation.md](documentation.md) | `DOC` | Three project documents, ownership matrix, STE subset, glossary, `CLAUDE.md`. |

The full rule index is in `docs/standards-catalog.md`.

## Required structure of a standard

Each standard has these H2 sections, in this order:

1. Purpose
2. Scope
3. Mandatory requirements
4. Recommended practices
5. Optional practices
6. Anti-patterns
7. Implementation examples
8. Validation requirements
9. Source references

## Naming and ID conventions

- Rule ID format: `<PREFIX>-<LEVEL><NN>`. Example: `PY-M01`.
- Level letters: `M` mandatory (MUST), `R` recommended (SHOULD), `O` optional (MAY).
- Numbers are two digits and never reused. A removed rule keeps its number and is marked `(withdrawn)`.
- The decision ID follows in brackets: `PY-M01 [D-01] MUST ...`.
- Standard files use lowercase kebab-case names.
- Compose service names, database names and env prefixes follow `standards/database.md` and `standards/python.md`.

## Cross-reference rule

A rule lives in exactly one standard. Other standards link to it. They do not copy it.

| Topic | Owner |
|---|---|
| Dockerfile and compose details | `docker.md` |
| Secrets, passwords, JWT, CORS, uploads | `security.md` |
| Migrations and database provisioning | `database.md` |
| VPS, nginx, TLS, `config/infrastructure.yaml` | `infrastructure.md` |
| CI workflow and deploy job mechanics | `cicd.md` |
| Project documents and `CLAUDE.md` | `documentation.md` |

Link format: `See standards/<file>.md#<anchor>` or the rule ID, for example `See DOCKER-M07`.

## Out of scope (D-74)

React and Vite conventions are out of scope for version 1. Standards cover only integration points: build args, nginx, i18n and CORS.
