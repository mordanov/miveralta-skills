# Platform architecture

## Purpose

The platform makes new Python services and Telegram bots follow the same rules as the owner's best existing repositories. It has four parts. Each part has one job.

| Part | Job | Where |
|---|---|---|
| Standards | State the rules. One rule has one ID and cites one decision. | `standards/` |
| Skills | Tell Claude Code how to apply the rules for one kind of task. | `skills/` |
| Templates | Give a working starting point that already follows the rules. | `templates/` |
| Scripts | Create, check and install. | `scripts/` |

Research (`research/`) is the evidence. `research/decisions-and-rationale.md` is the single authority for decisions. If a standard, Skill or template disagrees with it, the standard, Skill or template is wrong.

## Flow of knowledge

```
source repositories (read-only)
        |  analysis
        v
research/evidence  ->  research/decisions-and-rationale.md (D-01..D-74)
                                  |
          +-----------------------+-----------------------+
          v                       v                       v
     standards/               templates/               scripts/
   (rule IDs cite D-xx)   (follow the rules)     (scaffold, validate)
          ^
          |  referenced by path, never copied (D-73)
       skills/
```

## Standards hierarchy

1. Security and safety.
2. Mandatory standards (`*-M*`).
3. Project-specific requirements (project `CLAUDE.md`, project `docs/decision-log.md`).
4. Recommended practices (`*-R*`).
5. Optional practices (`*-O*`).

A project can override levels 4 and 5. A project cannot weaken levels 1 and 2 without a recorded exception. See `standards/README.md`.

## Skills

- 13 Skills. Each has `SKILL.md` (short) and `references/` (detail).
- `project-bootstrap` is the only orchestrator. It calls other Skills. Other Skills never call it.
- The hand-off graph has no cycles. `scripts/validate.sh` checks this.
- Skills find the platform with this rule: resolve the real path of the Skill directory and go up two levels. This works for symlink installs. For copy installs in a project, the platform paths are not available; use the symlink install or keep the platform checked out and linked.

## Deployment model the standards describe

- **Shared VPS mode.** Each app repository builds an image and deploys through SSH to the shared `web-folders` stack. The stack owns nginx, certbot and one PostgreSQL cluster with a database and a role for each app. An app never edits another app's files.
- **Standalone mode.** The app repository holds a complete `docker-compose.yml`.

The deployment parameters (host, user, paths) are in `config/infrastructure.yaml`. This file is git-ignored. `config/infrastructure.example.yaml` shows the shape.

## Safety design

- Scripts never overwrite: `install-skills.sh` reports a conflict; `scaffold.sh` refuses a non-empty target.
- Scripts never connect to servers. Deployment is done by the generated project's CI, not by this repository.
- The validators check for secret-like strings. They are a safety net, not a guarantee.
