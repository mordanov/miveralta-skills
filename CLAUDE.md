# Personal Engineering Platform

This repository holds standards, Claude Code Skills, templates and scripts for the owner's Python services and Telegram bots. The standards come from an analysis of the owner's existing repositories (`research/`).

## Hard rules

- The source repositories next to this one are read-only. Never modify, build, start or deploy them.
- Never read or write real secrets. Variable names are allowed. Values are not.
- Never overwrite an existing file or an existing Skill. Report the conflict.
- Never claim that something was tested if it was not run. Never claim ASD-STE100 compliance (`standards/documentation.md`, D-64).
- Do not change a recorded decision in `research/decisions-and-rationale.md` without asking the owner.

## Layout

| Path | Content |
|---|---|
| `standards/` | 11 standards with rule IDs (`PY-M01`). Hierarchy: `standards/README.md`. |
| `skills/` | 13 Skills. Canonical source. Installed by symlink or copy. |
| `templates/` | `python-service`, `telegram-bot`, `docker-compose`, `github-actions`, `docs`. |
| `scripts/` | Tooling. All are POSIX-friendly bash plus Python 3. |
| `config/` | `infrastructure.example.yaml`. Your `infrastructure.yaml` is git-ignored. |
| `research/` | Inventory, analysis, decisions (D-01..D-74). `research/evidence/` has the raw notes. |
| `docs/` | Catalogs, architecture, usage guide, scenarios, decision log. |

## Commands

```bash
scripts/validate.sh            # structure: Skills, standards, templates, scripts, links
scripts/lint.sh                # bash -n, shellcheck (if installed), YAML, Python syntax
scripts/test.sh                # self-tests in temp dirs; add --full to run uv + check.sh in scaffolds
scripts/validate-docs.sh --docs-dir DIR   # check an app's three documents
scripts/install-skills.sh [--project DIR] [--copy] [--dry-run]
scripts/scaffold.sh <python-service|telegram-bot> <target> --name N [--db] [--public --domain D]
```

Run `scripts/validate.sh && scripts/lint.sh && scripts/test.sh` before you finish any change here.

## Conventions for editing this repository

- Standards: keep the 9 sections. Each rule line starts with `` - `ID [D-xx]` ``. Add the rule to `docs/standards-catalog.md`.
- Skills: `SKILL.md` stays short. Put detail in `references/`. Use `<platform>/…` paths. Hand-offs stay acyclic. Only `project-bootstrap` orchestrates.
- Documents for apps: write for the ASD-STE100 subset in `standards/documentation.md`. Keep sentences short.
- Conventional Commits. One decision per entry in `docs/decision-log.md`.
- `.specify/` or speckit files in a project coexist with this platform (D-69). Do not delete them.
