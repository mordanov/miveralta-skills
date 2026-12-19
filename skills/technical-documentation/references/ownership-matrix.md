# Documentation ownership matrix

One topic has one owner document. Other documents link to the owner section (relative link) and do not repeat the text. (D-62)

Abbreviations: UG = `docs/user-guide.md`. DAG = `docs/deployment-administration-guide.md`. CG = `docs/contribution-guide.md`.

| Topic | Owner | Others |
|---|---|---|
| What the application does, who uses it | UG | CG, DAG link |
| Features, screens, bot commands | UG | - |
| Supported languages (user view) | UG | CG links for adding a language |
| Troubleshooting from the user side | UG | - |
| Installation on a server, prerequisites | DAG | - |
| Environment variables (names, meaning, required or not) | DAG | CG links |
| Docker, compose, ports, volumes | DAG | CG links |
| Database provisioning, migrations in production | DAG | CG links for creating a migration |
| Backup and restore | DAG | - |
| Nginx, domain, TLS | DAG | - |
| Deployment, rollback, CI secrets (names only) | DAG | CG links |
| Monitoring, logs, health endpoints | DAG | - |
| Operational troubleshooting | DAG | - |
| Local development setup | CG | - |
| Project structure, architecture | CG | - |
| Running tests, lint, type check | CG | DAG links |
| Creating a migration (developer view) | CG | - |
| Adding a language or a bot command | CG | - |
| Code conventions, commit and branch rules | CG | - |
| Decision records | `docs/decision-log.md` | all link |
| Glossary and approved terms | `docs/glossary.md` | all link |

Rule: when a fact changes, change it in the owner document only, then check the links.
