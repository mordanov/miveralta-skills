---
name: standards-code-review
description: Reviews a diff, pull request, branch or whole repository against the platform standards and reports findings by severity (Critical, High, Medium, Low) with rule ID, location and remediation. Covers architecture, code quality, security, errors, tests, database changes, deployment impact, documentation and compatibility with existing projects. Read-only unless asked to fix. Use when the user says "review this PR against our standards", "standards review", "check my changes", "audit this repo", or "is this safe to merge".
---

# standards-code-review

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Named `standards-code-review` to avoid a clash with the built-in `code-review` skill (D-71). Checklist: `references/review-checklist.md`. Output format: `references/report-template.md`.

## When to use
- A change set or repository must be checked against `<platform>/standards/`.

## When NOT to use
- A generic bug hunt with no standards context (the built-in `code-review` fits).

## Inputs to collect
- Target: diff range, PR number, branch or path. Scope: all areas or a subset. Is fixing allowed? Default: NO (read-only).

## Procedure
1. Get the change: `git diff <base>...<head>` and `git diff --stat`. For a repo audit, list tracked files first. Do not open real `.env` or key files; check them with `git ls-files` only.
2. Identify applicable standards from the files touched (python.md, testing.md, database.md, docker.md, infrastructure.md, cicd.md, security.md, internationalization.md, telegram-bots.md, documentation.md under `<platform>/standards/`).
3. Walk `references/review-checklist.md` by area. For each finding record: severity, rule ID (from the standard; if none, a decision ID D-xx from `<platform>/research/decisions-and-rationale.md`), file:line, what is wrong, why it matters, remediation.
4. Severity: Critical = secret exposure, data loss, auth bypass, deploy of untested or destructive change. High = mandatory rule broken with real risk. Medium = mandatory rule broken with low risk, or recommended rule broken with real cost. Low = style, optional, recommendation. Apply the hierarchy: security, mandatory, project, recommended, optional (D-72).
5. Check that a project override of a mandatory rule has a recorded exception in `docs/decision-log.md` (D-72).
6. Check existing-project compatibility: do not demand rewrites of working legacy code (for example sync psycopg3, Poetry); list as Low unless it breaks a mandatory safety rule.
7. Do not report what you did not verify. Mark uncertain items "unverified". Say which checks (tests, linters) were not run.
8. Output with `references/report-template.md`, ordered Critical first. End with a verdict: block, fix first, or acceptable.
9. Apply fixes only when the user asked. Then make the smallest change per finding and re-run the checks.

## Decision points
- Optional components (PostgreSQL, nginx, i18n, workers): never flag their absence.
- Missing docs for a component that exists: Medium.

## Rules that matter most
- Never print secret values in the report; give file and line only.
- Cite the rule; no rule, no finding (put pure opinion under "Notes").

## Validation
```
<platform>/scripts/validate.sh <project>
<platform>/scripts/lint.sh <project>
<platform>/scripts/test.sh <project>
```
Run what is available; state what was not run.

## Hand-offs
Hand-offs: python-development, testing, postgres-integration, docker-infrastructure, nginx-integration, cicd-setup, vps-deployment, telegram-bot-development, internationalization, technical-documentation (name the matching skill in each remediation; invoke only if the user asked to fix).
