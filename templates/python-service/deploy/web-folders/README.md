# Shared VPS integration (web-folders)

Purpose: add this application to the shared `web-folders` infra repository without editing other applications.

Prerequisites:

- Access to the infra repository.
- The application image is published to GHCR by the CI workflow.

## Steps

1. Copy `compose.snippet.yaml` services into the infra `docker-compose.yaml`. Add new services only.
2. Add `__APP_PREFIX___POSTGRES_DB`, `_USER` and `_PASSWORD` to the `environment:` of `recipes-db` and `db-password-sync` in the infra compose file. The password has no default: use `${__APP_PREFIX___POSTGRES_PASSWORD:?...}`.  # [db]
3. Add the variables from the snippet header to the infra `.env.example` (secrets empty) and to the VPS `.env`. Fill the VPS `.env` before the change reaches the VPS: a missing `${VAR:?}` value breaks `docker compose` for all applications.
   In the infra `.github/workflows/deploy-vps.yml`, add one `VAR="${VAR:-placeholder-...}" \` line for each `${VAR:?}` of the snippet to the step `Validate docker-compose`.
4. Add `sites.snippet.yaml` to the `sites:` list in the infra `sites.yaml`.  # [public]
5. Copy the three nginx templates from `deploy/web-folders/nginx/templates/` to the infra `nginx/templates/`. Public mode only.
6. Add the variables `__APP_PREFIX___PRIMARY_DOMAIN` and `__APP_PREFIX___SERVER_NAMES` to the nginx service environment in the infra compose file. Public mode only.
7. Open a pull request in the infra repository.

Assumption: the manifest accepts a site without a `domain` block only when the infra scripts allow it. This template always includes the block in public mode.

## Warnings

- Never edit the services, volumes or templates of another application.
- Run `nginx -t` before each reload. Never ignore its result.
- The first certificate is issued with the infra script `issue-certificates.sh`.
