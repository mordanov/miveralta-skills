---
name: vps-deployment
description: Deploys and onboards an app on the shared web-folders VPS - reads names and paths from config/infrastructure.yaml, defines the infra-repo change for a new app (sites.yaml entry, nginx templates, compose snippet, env prefix), the remote deploy script rules (flock, health gate, rollback), and the safety rules (never down -v, never restart unrelated apps, never print keys). Use when the user says "deploy to the VPS", "onboard the app to web-folders", "add the app to the shared compose", "rollback the deployment", or "set the deploy secrets".
---

# vps-deployment

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Rules: `<platform>/standards/infrastructure.md`, `cicd.md`, `security.md`. Config: `<platform>/config/infrastructure.yaml` (copy of `config/infrastructure.example.yaml`; names and paths only). Infra-repo checklist: `references/onboarding-checklist.md`.

## When to use
- First deployment of an app to the shared VPS, a deploy or rollback change, or setting up deploy secrets.

## When NOT to use
- Standalone mode with no shared VPS.

## Inputs to collect
- App name and `<APP>` prefix, image name, health URL, uses PostgreSQL?, public?, infra repo path and VPS names from `config/infrastructure.yaml`. If the file is missing, ask the user to copy the example; do not invent values (D-32).

## Procedure
1. Read `<platform>/config/infrastructure.yaml`. Use only names and paths from it.
2. Prepare the infra-repo change as NEW files or NEW entries only (D-31): compose service block with `<APP>_` prefixed variables mapped to plain names (D-07), `<APP>_IMAGE_TAG` (D-38), optional migrate service (D-19), optional `sites.yaml` + nginx templates, optional database block (D-20). Source files are in the project's `deploy/web-folders/`.
3. Set GitHub secrets by NAME only (D-36): `VPS_HOST`, `VPS_USER`, `VPS_PORT`, `VPS_SSH_KEY`, `VPS_KNOWN_HOSTS`, `VPS_WEB_FOLDERS_DIR`. Tell the user which names to create; never ask them to paste values into chat.
4. Remote deploy script (template `<platform>/templates/github-actions/deploy-web.sh`): `flock`, validate sha format, pull, `up -d --no-deps <app services>`, health gate, rollback to the recorded previous tag on failure (D-38, D-39).
5. Production secrets live in the VPS `.env` (mode 0600, owner deploy) and are required by compose with `${VAR:?}` (D-43).
6. Verify: health endpoint returns OK; container healthy; other apps untouched.
7. Rollback: set `<APP>_IMAGE_TAG` to the previous recorded tag and `up -d --no-deps <app services>`.

## Decision points
- Database: needs the infra repo to create database and role first. Public: add the nginx change (see hand-offs). Neither is mandatory.
- Running commands over SSH on the VPS: do it only when the user explicitly asks and tool permissions allow. Otherwise produce the commands and the diff for the user.

## Rules that matter most
- NEVER `docker compose down -v`, `docker volume prune`, `docker system prune --volumes` (D-28).
- NEVER restart or recreate services of other apps; always `--no-deps <target>` (D-28).
- NEVER print, log or commit keys, tokens, `.env` contents, or `VPS_KNOWN_HOSTS` guessed by `ssh-keyscan` at deploy time (D-39).
- Never edit another app's template, volume or service (D-31).

## Validation
```
<platform>/scripts/validate.sh <project>
docker compose -f <infra compose> config -q    # in the infra repo
```

## Hand-offs
Hand-offs: nginx-integration (public site entry and templates), docker-infrastructure (compose and image rules).
