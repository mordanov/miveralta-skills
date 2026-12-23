---
name: project-bootstrap
description: Orchestrates creation of a new Python service or Telegram bot project from the platform templates. Asks only the essential questions (app type, name, shared VPS or standalone, PostgreSQL, public HTTPS domain, i18n, background worker), runs scripts/scaffold.sh, locks dependencies with uv, fills the project CLAUDE.md, hands off to the topic skills and validates the result. Use when the user says "create a new project", "bootstrap a service", "new telegram bot", "start a new app from the platform", or "scaffold".
---

# project-bootstrap

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

## When to use
- A new application repository must be created from the platform templates.

## When NOT to use
- The project exists already: use `project-discovery` first, then the topic skills.
- Only one concern is needed (for example CI): call that topic skill directly.

## Inputs to collect
Ask in ONE batch, only what is unknown. Full list with defaults: `references/questions.md`.
1. App type: `python-service` or `telegram-bot`.
2. App name (kebab-case) and target directory.
3. Deployment mode: shared VPS or standalone (D-30).
4. PostgreSQL? (default no, D-16).
5. Public HTTPS and domain? (default no, D-33).
6. i18n? (default no, D-50).
7. Background worker? (default no).

Do not add a component that the answers did not ask for. Do not create microservices: one repository, one deployable app.

## Deployment mode decision (do not skip, do not default to "no pipeline")
Decide the mode from signals before you ask; ask only when the signals conflict or are absent (D-30).
- **Shared VPS** when any signal is present: a hostname under the owner's domain (for example `*.miveralta.ru`), the words VPS, web-folders, deploy or production in the request or project `CLAUDE.md`, a GitHub remote owned by the platform owner, or sibling repositories that deploy to web-folders.
- **Standalone** only when the user says so, or when there is no deploy target at all.
- Authoring the pipeline (`ci-cd.yml`, `deploy-web.sh`) and the infra snippets (`deploy/web-folders/`) is writing files. It is NOT a deployment. Do it for every shared-VPS project, even if the project `CLAUDE.md` says to deploy only on request. Running a deploy, pushing, SSH, DNS or an infra-repo change still needs an explicit request.
- Record the decided mode and its signals in `docs/decision-log.md`.

## Existing repository (scaffold is not an option)
`scaffold.sh` refuses a non-empty target. In that case it never runs, so the CI/CD files it would add are silently missing. Do this instead:
1. Run `project-discovery` and note the deployment mode and the gaps.
2. For shared VPS: apply `cicd-setup` and `vps-deployment` by hand, starting from the templates in `<platform>/templates/github-actions/` and `<platform>/templates/*/deploy/`.
3. A multi-container app (own frontend, sidecar, one-shot jobs) follows the multi-image rules of `cicd-setup` and the multi-service rules of `vps-deployment` (each skill has its own reference file for them).
4. Report any template file you did not apply and why.

## Procedure
1. Collect answers. Confirm the target directory is empty or absent.
2. Scaffold: `<platform>/scripts/scaffold.sh <python-service|telegram-bot> <target> --name <name> [--db] [--public --domain <domain>] [--python 3.12] [--description "<text>"]`.
3. In the target: `uv lock && uv sync`. Do not hand-write the lock file.
4. Fill the project `CLAUDE.md` with purpose, stack, real run/test/lint/migrate commands, structure, hard rules and links to `<platform>/standards/` (D-66).
5. Hand off for each chosen component (order below).
6. `git init`, first commit only if the user asked.
7. Validate (see Validation). Fix findings. Report.

## Decision points and hand-offs
| Answer | Action |
|---|---|
| Python code layout, config, logging | `python-development` |
| Tests | `testing` |
| PostgreSQL = yes | `postgres-integration` |
| Docker/compose beyond template defaults | `docker-infrastructure` |
| Public = yes | `nginx-integration` |
| Shared VPS mode (decided from signals, see above) | `vps-deployment` (infra-repo change) and `cicd-setup`. Both are mandatory, not optional |
| Standalone mode | `cicd-setup` with build and test jobs only; no deploy job unless asked |
| Bot | `telegram-bot-development` |
| i18n = yes | `internationalization` |
| Always | `technical-documentation` (three documents) |

Hand-offs: project-discovery, python-development, testing, postgres-integration, docker-infrastructure, nginx-integration, cicd-setup, vps-deployment, telegram-bot-development, internationalization, technical-documentation.

## Rules that matter most
- Level order: security, mandatory, project, recommended, optional (D-72). See `<platform>/standards/README.md`.
- Never put secret values in files. `.env.example` has names only (D-06, D-42).
- Never overwrite `.specify/`, `specs/` or an existing CLAUDE.md (D-69). If one exists, merge by hand.

## Validation
In the new project: `./scripts/check.sh`. From the platform: `<platform>/scripts/validate.sh <target>` and `<platform>/scripts/validate-docs.sh <target>`. Checklist: `references/bootstrap-checklist.md`.

## Report
List: answers, flags used, files created, commands run with real exit status, validation output summary, skipped items and reasons. State plainly any check that was not run.
