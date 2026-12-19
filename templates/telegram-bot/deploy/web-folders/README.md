# Shared VPS integration (web-folders)

Purpose: add this bot to the shared `web-folders` infra repository as a worker, without editing other applications.

Prerequisites:

- Access to the infra repository.
- The bot image is published to GHCR by the CI workflow.

A bot has no domain and no nginx template. It belongs to the `workers:` list of the manifest.

## Steps

1. Copy the services from `compose.snippet.yaml` into the infra `docker-compose.yaml`. Add new services only.
2. Add the variables named in the snippet header to the infra `.env.example` and to the VPS `.env`.
3. Add `workers.snippet.yaml` to the `workers:` list in the infra `sites.yaml`.
4. Open a pull request in the infra repository.

## Warnings

- Run one poller per bot token. Stop the local bot before the VPS bot starts.
- Never edit the services or volumes of another application.
- The compose snippet publishes no ports.
