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
2a0. Naming: the `sites.yaml` `id` is kebab-case and the nginx template files are `<id>-http`, `<id>-http-redirect`, `<id>-https` with the same prefix (the infra `nginx/start.sh` builds file names from `id`). Choose `priority` as the next free number after the highest one in `sites.yaml`.
2a. Apply the compose change to the infra repo when the user has it locally. Follow the infra repo's own `documentation/onboarding.md` (and read the other files in its `documentation/`) first; it is the owner of the procedure. The first deploy fails with `no such service: <app>-migrate` while the services are missing from the VPS `docker-compose.yaml`. Add only; never edit another app's lines:
   - Services go into the `services:` block with the real image owner (no `<owner>` placeholder). There is no placement rule.
   - Database: `<APP>_POSTGRES_DB/_USER/_PASSWORD` in BOTH `recipes-db` and `db-password-sync` environments (name and user may have `:-` defaults; the password has NO default: `${<APP>_POSTGRES_PASSWORD:?...}`), plus a `db:` block in `sites.yaml` (`workers:` when there is no public domain, `sites:` with `domain:` and three nginx templates when public). App and migrate services depend on `recipes-db: service_healthy` and `db-password-sync: service_completed_successfully`; the app and bot wait for the migrate service.
   - Every `${VAR:?}` needs one `VAR="${VAR:-placeholder-...}" \` line in the `Validate docker-compose` step of the infra `.github/workflows/deploy-vps.yml`, including `<APP>_IMAGE_TAG`. Secrets and passwords always use `:?` and never have a default, so a missing value fails the pipeline. Use `:-` defaults only for non-secret values. The placeholder lives only in CI.
   - Add the variable names to the infra `.env.example`, with secrets and passwords empty. Real values go to the VPS `.env` by the user.
   - A service in the same compose stack (for example `archive-backend`) is reachable on the default network; add `networks` only for a service outside the stack.
   - Warn the user: `${VAR:?}` is checked for the whole file, so a missing value breaks `docker compose` for ALL apps. The VPS `.env` must hold every new required variable BEFORE the infra change is merged or pulled on the VPS.
3. Set GitHub secrets by NAME only (D-36): `VPS_HOST`, `VPS_USER`, `VPS_PORT`, `VPS_SSH_KEY`, `VPS_KNOWN_HOSTS`, `VPS_WEB_FOLDERS_DIR`. Tell the user which names to create; never ask them to paste values into chat.
4. Remote deploy script (template `<platform>/templates/github-actions/deploy-web.sh`): `flock`, validate sha format, pull, `up -d --no-deps <app services>`, health gate, rollback to the recorded previous tag on failure (D-38, D-39).
5. Production secrets live in the VPS `.env` (mode 0600, owner deploy) and are required by compose with `${VAR:?}` (D-43).
6. Verify: health endpoint returns OK; container healthy; other apps untouched.
7. Rollback: set `<APP>_IMAGE_TAG` to the previous recorded tag and `up -d --no-deps <app services>`.

## Decision points
- Multi-service app: decide per compose service with `references/multi-service-apps.md`. Own database service: drop it (the shared cluster is used). One-shot migrate, workers and sidecars: keep, with the `<app>-` prefix. Static frontend: keep as its own service and route it in the nginx templates. Use ONE `<APP>_IMAGE_TAG` for all images built from the same commit.
- Image owner: from `git remote get-url origin`. Use no `<owner>` placeholder in an applied change. If there is no remote, ask.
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
docker compose --env-file <temp file with dummy values for every ${VAR:?}> config -q    # in the infra repo; never use the real .env; the CI placeholders must cover the same variables
```

## Hand-offs
Hand-offs: nginx-integration (public site entry and templates), docker-infrastructure (compose and image rules).
