# Documentation templates

`scripts/scaffold.sh` copies these files into `docs/` of every new project.

| File | Owner of |
|---|---|
| `user-guide.md` | What the application does and how a user works with it. |
| `deployment-administration-guide.md` | Install, configure, deploy, operate, back up, recover. |
| `contribution-guide.md` | Local setup, code structure, tests, migrations, Git and review rules. |
| `glossary.md` | Approved terms. All documents use them. |
| `decision-log.md` | Decisions and recorded exceptions. |

## Ownership matrix

Each topic has one owner document. The other documents link to it and do not copy it. The full matrix is in `standards/documentation.md`.

## Rules

- Required section titles are fixed. The validator checks them.
- A section that does not apply says `Not applicable:` and gives one reason.
- Run `scripts/validate-docs.sh <project-dir>` before each commit that changes documents. Use `--allow-placeholders` on these templates.
- The validator checks a subset of Simplified Technical English. It does not prove ASD-STE100 compliance.
