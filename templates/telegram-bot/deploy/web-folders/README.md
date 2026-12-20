# Shared VPS integration (web-folders)

Purpose: add this bot to the shared `web-folders` infra repository as a worker, without editing other applications.

Prerequisites:

- Access to the infra repository.
- The bot image is published to GHCR by the CI workflow.

A bot has no domain and no nginx template. It belongs to the `workers:` list of the manifest.

## Steps

1. Copy the services from `compose.snippet.yaml` into the infra `docker-compose.yaml`. Add new services only.
2. Add `__APP_PREFIX___POSTGRES_DB`, `_USER` and `_PASSWORD` to the `environment:` of `recipes-db` and `db-password-sync` in the infra compose file. The password has no default: use `${__APP_PREFIX___POSTGRES_PASSWORD:?...}`.  # [db]
3. Add the variables named in the snippet header to the infra `.env.example` (secrets empty) and to the VPS `.env`. Fill the VPS `.env` before the change reaches the VPS: a missing `${VAR:?}` value breaks `docker compose` for all applications.
   In the infra `.github/workflows/deploy-vps.yml`, add one `VAR="${VAR:-placeholder-...}" \` line for each `${VAR:?}` of the snippet to the step `Validate docker-compose`.
4. Add `workers.snippet.yaml` to the `workers:` list in the infra `sites.yaml`.
5. Open a pull request in the infra repository.

## Warnings

- Run one poller per bot token. Stop the local bot before the VPS bot starts.
- Never edit the services or volumes of another application.
- The compose snippet publishes no ports.
