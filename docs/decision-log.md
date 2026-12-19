# Platform decision log

Decisions about the product rules (D-01..D-74) are in [research/decisions-and-rationale.md](../research/decisions-and-rationale.md). This file records decisions about the platform repository itself and open questions.

## Decisions

| Date | Decision | Reason |
|---|---|---|
| 2026-12-19 | Skills are canonical in `skills/` and are installed by symlink (D-70). | One editable source. No copies drift. |
| 2026-12-19 | `code-review` is named `standards-code-review` (D-71). | A built-in `code-review` exists. |
| 2026-12-19 | `research/decisions-and-rationale.md` is the single authority. Standards cite it. | Prevents contradictory rules. |
| 2026-12-19 | The documents standard is an ASD-STE100-inspired subset with a disclaimer (D-64). | The official specification was not available. |
| 2026-12-19 | Frontend conventions are out of scope (D-74). | The mission targets Python services and bots. |
| 2026-12-19 | Templates use `__TOKEN__` tokens, `# [db]` and `# [public]` line markers, and `__db__/` and `__public__/` directories. | One template tree gives four variants without duplicate files. |

## Open questions and assumptions

These came out of the work and need an owner decision. None of them blocks use.

1. SQLite is allowed for apps with no PostgreSQL need (`DB-O03`). D-12 forbids SQLite for apps that use PostgreSQL. The standards scope D-12 that way. Confirm.
2. The banned-verb list in `standards/documentation.md` (`utilize`, `perform`, `commence`) is an assumption. D-63 gave no list.
3. D-38 allows a `latest` image alias. The infrastructure repository selects by `sha-` tag. The alias is optional (`CICD-O01`).
4. Plural and currency rules (D-52) have no repository precedent. They are marked as unsupported by evidence.
5. Webhook mode (D-54, `TG-O02`) and standalone reverse proxy (`INFRA-O03`) are assumptions. No repository uses them.
6. D-02 makes uv mandatory and also accepts Poetry for existing projects (`PY-O02`).
7. Standards section 9 paths come from the decisions document. Not every path was re-checked against the source repositories.
8. Code, YAML and bash examples inside the standards were not executed.

## Exceptions

None recorded.
