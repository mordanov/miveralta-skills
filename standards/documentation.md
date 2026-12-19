# Documentation standard

## 1. Purpose

Give every application exactly three project documents, with one owner per topic, written in clear and checkable language. Also define the `CLAUDE.md` file that guides Claude Code.

## 2. Scope

Applies to each application in the platform. Templates are in `templates/docs/`: `user-guide.md`, `deployment-administration-guide.md`, `contribution-guide.md`, `glossary.md` and `decision-log.md`. Standards files in this repository are not subject to the STE rules. The STE rules apply only to the three project documents (D-63). Technical content comes from the other standards. This file does not repeat it.

## 3. Mandatory requirements

- `DOC-M01 [D-62]` Each applicable application MUST have exactly three documents: `docs/user-guide.md`, `docs/deployment-administration-guide.md` and `docs/contribution-guide.md`.
- `DOC-M02 [D-62]` The project MUST keep a documentation ownership matrix. It assigns each topic to one document. See the matrix below.
- `DOC-M03 [D-62]` A document MUST link to the owner of a topic. It MUST NOT repeat the content.
- `DOC-M04 [D-63]` The three documents MUST use Simplified Technical English (STE) rules as enforced by `scripts/validate-docs.sh`: a procedure sentence has at most 20 words, any other sentence has at most 25 words, there are no contractions, and no banned verbs from the glossary.
- `DOC-M05 [D-63]` The documents MUST use only terms from `docs/glossary.md`. Warnings MUST come before the steps they apply to. A `Prerequisites:` line MUST come before each procedure. Procedure steps MUST be numbered.
- `DOC-M06 [D-64]` The platform MUST NOT claim ASD-STE100 compliance. See the limitation below.
- `DOC-M07 [D-66]` Each project MUST have a `CLAUDE.md` with: purpose, stack, the real run, test, lint and migrate commands, structure, hard rules, and links to the standards.
- `DOC-M08 [D-66]` `CLAUDE.md` MUST include the four behavior rules: think before coding, simplicity first, surgical changes, goal-driven execution.
- `DOC-M09 [D-72]` A recorded exception to a mandatory rule MUST be written in `docs/decision-log.md`. See `standards/README.md`.
- `DOC-M10 [D-23]` The administration guide MUST hold the backup and restore procedure. See `DB-M09`.

## 4. Recommended practices

- `DOC-R01 [D-65]` A project SHOULD keep a glossary `docs/glossary.md` with approved terms and an `_Avoid_:` column.
- `DOC-R02 [D-65]` A project with many domain terms SHOULD keep a `CONTEXT.md` domain glossary.
- `DOC-R03 [D-68]` Decisions SHOULD be recorded in `docs/decision-log.md` (date, decision, reason). Do not reverse a recorded decision without asking the owner.
- `DOC-R04 [D-67]` Documentation changes SHOULD use Conventional Commits (`docs: ...`).
- `DOC-R05 [D-63]` `scripts/validate-docs.sh` SHOULD run in CI and in pre-commit.

## 5. Optional practices

- `DOC-O01 [D-68]` Larger decisions MAY use ADRs (home-resource-consumption style).
- `DOC-O02 [D-62]` A project MAY split user and developer docs into folders (`docs/user/`, `docs/developer/`) as solfeo-exercises does, if the three owner documents still exist.
- `DOC-O03 [D-69]` A project MAY keep `specs/` and `.specify/` next to the documents. The platform never overwrites them.

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| Stale docs that no longer match the code | news-site, fitstars, family-assistant | One owner per topic. Update with the code. |
| `CLAUDE.md` with behavior text only and no commands | doc-forge, math-racers, fuel-weather-bot, google-timeline | Add real commands (`DOC-M07`). |
| No real run, test or lint command in any `CLAUDE.md` | all inspected repos | Fill in `CLAUDE.md`. |
| Same procedure copied in several files | not tied to one repo; seen as drift in news-site | Link to the owner. |
| Claiming full ASD-STE100 compliance | not allowed by the platform | State the subset (`DOC-M06`). |

## 7. Implementation examples

### Ownership matrix

| Topic | Owner document | Others |
|---|---|---|
| What the app does, how to use it | `user-guide.md` | Link only. |
| Error messages and what to do | `user-guide.md` | Link only. |
| Install, configure, deploy | `deployment-administration-guide.md` | Link only. |
| Environment variables | `deployment-administration-guide.md` | `contribution-guide.md` links. |
| Backup, restore, rollback | `deployment-administration-guide.md` | Link only. |
| Monitoring, logs, health | `deployment-administration-guide.md` | Link only. |
| Local setup, run, test, lint | `contribution-guide.md` | `CLAUDE.md` holds the commands, links here. |
| Code structure, migrations | `contribution-guide.md` | Link only. |
| Commit and review rules | `contribution-guide.md` | Link only. |
| Terms | `glossary.md` | All documents use the terms. |
| Decisions and exceptions | `decision-log.md` | Link only. |

### STE rules checked by `scripts/validate-docs.sh`

| Rule | Limit |
|---|---|
| Procedure sentence | At most 20 words. |
| Other sentence | At most 25 words. |
| Contractions (`don't`, `it's`) | None. |
| Banned verbs | Listed in the glossary. Assumption: the starting list is `utilize`, `perform`, `commence`. |
| Terms | Only from `docs/glossary.md`. |
| Warning | Before the step it applies to. |
| Procedure | `Prerequisites:` line first, then numbered steps. |

### Glossary entry

```markdown
| Term | Meaning | _Avoid_ |
|---|---|---|
| deploy | Put a new version of the app on the server. | release, ship, push live |
| health check | A request that tells if the app works. | ping, heartbeat (for web apps) |
```

### Procedure example

```markdown
## Restart the application

Prerequisites: You have SSH access to the server.

WARNING: Do not run `docker compose down -v`. It deletes data.

1. Connect to the server.
2. Go to the web-folders directory.
3. Run `docker compose up -d --no-deps myapp`.
4. Make sure the health check shows `healthy`.
```

### `CLAUDE.md` skeleton

```markdown
# <Project>
Purpose: <one sentence>.
Stack: Python 3.12, FastAPI, PostgreSQL 18, uv, ruff.

## Commands
- Run: `docker compose up --build`
- Test: `uv run pytest`
- Lint: `uv run ruff check . && uv run ruff format --check .`
- Migrate: `uv run alembic upgrade head`

## Structure
app/ (api, services, repositories, models), tests/, deploy/web-folders/

## Hard rules
- Follow the platform standards in `standards/`.
- No secret in git. No migration in `CMD`.

## Behavior
1. Think before coding. 2. Simplicity first. 3. Surgical changes. 4. Goal-driven execution.
```

### ASD-STE100 limitation (D-63, D-64)

The official ASD-STE100 Issue 9 specification and dictionary are not available locally. The platform did not read them. The validator checks only a subset of STE principles: sentence length, contractions, listed banned words, term list and structure. The platform does not claim ASD-STE100 compliance. A document that passes `scripts/validate-docs.sh` follows the checked subset only. An owner who needs formal compliance must check the documents against the official specification.

## 8. Validation requirements

- `ls docs/user-guide.md docs/deployment-administration-guide.md docs/contribution-guide.md` finds all three files (`DOC-M01`).
- `scripts/validate-docs.sh` exits 0 (`DOC-M04`, `DOC-M05`).
- `grep -n "ASD-STE100" docs/*.md` shows no compliance claim (`DOC-M06`).
- `grep -nE "^(Run|Test|Lint|Migrate)|^- (Run|Test|Lint|Migrate):" CLAUDE.md` finds the four commands (`DOC-M07`).
- `grep -n "think before coding\|Think before coding" CLAUDE.md` finds the behavior rules (`DOC-M08`).
- Every link in the three documents resolves. Run a link check, for example `lychee docs/`, when installed (`DOC-M03`).
- Every exception named in the code or CI has an entry in `docs/decision-log.md` (`DOC-M09`).
- The administration guide has a backup section with a dated restore test (`DOC-M10`).

## 9. Source references

- solfeo-exercises: `.github/instructions/docs.instructions.md`, doc tests, `docs/user/` and `docs/developer/`, `DECISIONS.md`, `CONTEXT.md`
- family-archive, family-assistant, fitstars: glossaries and `CONTEXT.md`
- home-resource-consumption: ADR-001 to ADR-005
- doc-forge, math-racers, fuel-weather-bot, google-timeline: `CLAUDE.md` with behavior text
- fitstars, Cooking_course: `CLAUDE.md` hard rules
- news-site, fitstars, family-assistant: stale docs
- Mission section 6 (three documents); see `research/evidence/group4-misc.md` for the missing ASD-STE100 files
- Decisions: D-23, D-62, D-63, D-64, D-65, D-66, D-67, D-68, D-69, D-72
