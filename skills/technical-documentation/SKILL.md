---
name: technical-documentation
description: Produces and maintains exactly three documents per application - docs/user-guide.md, docs/deployment-administration-guide.md and docs/contribution-guide.md - from the platform templates, using an ownership matrix (one owner document per topic) and a Simplified Technical English rules subset, then runs validate-docs.sh. Use when the user says "write the documentation", "update the docs", "user guide", "deployment guide", "contribution guide", "docs are outdated", or "check documentation language".
---

# technical-documentation

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Rules: `<platform>/standards/documentation.md`. Templates: `<platform>/templates/docs/`. Owners: `references/ownership-matrix.md`. Writing rules: `references/ste-rules.md`.

## When to use
- Creating, updating or checking application documentation.

## When NOT to use
- Code comments, README marketing text, or internal research notes. Do not add a fourth document type (D-62).

## Compliance statement (D-64)
The official ASD-STE100 Issue 9 specification and dictionary were NOT available and were not read. The platform checks only a SUBSET of Simplified Technical English principles (sentence length, contractions, listed banned words, structure). Do not claim ASD-STE100 compliance in any document or report.

## Inputs to collect
- Which components exist (database, public HTTPS, i18n, bot, worker), deployment mode, audience of each document, existing docs.

## Procedure
1. Create from `<platform>/templates/docs/` if a document is missing (`scaffold.sh` already copies them). Keep exactly three: `docs/user-guide.md`, `docs/deployment-administration-guide.md`, `docs/contribution-guide.md`. Extra files: only `docs/glossary.md` (D-65) and `docs/decision-log.md` (D-68).
2. Read the code, config and CI to gather FACTS (commands, env var names, ports, paths). Do not invent features. Write `TODO` for unknown facts and list them in the report.
3. Assign every topic to one owner using `references/ownership-matrix.md`. In other documents, link to the owner section; do not copy text.
4. Write in English, with the rules in `references/ste-rules.md`. Use only terms from `docs/glossary.md`; add new terms there.
5. Remove sections for components the project does not have (no database section without a database).
6. Never include secret values; give variable names only.
7. Validate: `<platform>/scripts/validate-docs.sh <project>`. Fix every reported line. Re-run until clean or report what remains.
8. Report: files changed, validator output, TODO list, and the compliance statement above.

## Decision points
- Existing docs in another structure: migrate content into the three documents; keep a redirect note only if the user wants.
- Non-English source docs: translate; do not keep two languages.

## Rules that matter most
- D-62 (three documents), D-63 (rules), D-64 (compliance claim). One owner per topic.

## Validation
```
<platform>/scripts/validate-docs.sh <project>
```
The pass result means only that the checked subset is satisfied.

## Hand-offs
Hand-offs: none (leaf skill).
