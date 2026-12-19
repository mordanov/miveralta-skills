---
name: project-discovery
description: Read-only inspection of an existing repository to find its stack, structure, existing AI instructions (CLAUDE.md, AGENTS.md, .claude, .specify, specs), dependency files, Docker/compose/nginx/CI files, env examples, database and migrations, i18n and bot code, then map it to the applicable platform standards and write a short discovery report. Use when the user asks to "analyze this project", "what stack is this", "check this repo against our standards", "onboard an existing project", or before changing an unfamiliar repository.
---

# project-discovery

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

## When to use
- An existing repository must be understood before work starts or before it is aligned with the standards.
- The user wants a list of gaps between a project and the platform standards.

## When NOT to use
- A new project is being created (nothing to inspect yet).
- The user wants a review of a diff or pull request.

## Hard rules
- Read-only. Do not edit, install, build, or run the project.
- Never print secret values. Never open real `.env`, `*.pem`, `*.key`, `credentials.json`, `*.session` files. Read `.env.example` only. Report only that such files exist and whether they are git-tracked (`git ls-files`).
- Never overwrite `.specify/` or `specs/` (D-69). Report them as existing.

## Inputs to collect
- Path of the target repository (default: current directory).
- Optional: the part the user cares about (for example "deployment only").

## Procedure
1. List the top level and `git ls-files | head -200` to see tracked structure.
2. Detect files with the lookup list in `references/detection-checklist.md`.
3. Determine the stack: Python version (`pyproject.toml`, `.python-version`, Dockerfile, CI), package manager, framework, async or sync, database, bot framework, i18n, background workers.
4. Select applicable standards using the table in `references/detection-checklist.md` (standard file per finding).
5. Compare against mandatory rules. Cite the rule ID and the file in `<platform>/standards/`. Use decision IDs from `<platform>/research/decisions-and-rationale.md` when no rule ID is known.
6. List missing or inconsistent configuration (Python version drift, lock file absent, tests not gating deploy, secrets tracked, no health endpoint, migrations in CMD).
7. Write the report with `references/discovery-report-template.md`. Keep it under one page. Show it in the reply. Write it to a file only when the user asks.

## Decision points
- Optional components (PostgreSQL, nginx/public access, i18n, workers) are reported as "present" or "absent". Do not recommend adding an absent one unless the user asked.

## Validation
- Check that every finding has a file path and (where applicable) a rule ID.
- Check that the report contains no secret value: `grep -nEi 'password=|secret=|token=' <report>` should show names only.

## Hand-offs
Hand-offs: none (leaf skill). In the report, name the matching topic area for each finding; do not invoke other skills.
