# GitHub Actions templates

Copied into every scaffolded project by `scripts/scaffold.sh`.

| File | Destination | Purpose |
|---|---|---|
| `ci-cd.yml` | `.github/workflows/ci-cd.yml` | quality, test, build, deploy (D-37 to D-39) |
| `deploy-web.sh` | `.github/scripts/deploy-web.sh` | remote roll-out with health gate and rollback |
| `dependabot.yml` | `.github/dependabot.yml` | weekly updates for pip, actions and Docker |

## Pipeline

1. `quality` runs ruff, format check, mypy and pip-audit.
2. `test` runs unit and integration tests. With `--db` it adds a PostgreSQL 18 service, a migration check and an `alembic check`.
3. `build` builds the image. It pushes `sha-<full commit>` to GHCR only on `main`.
4. `deploy` runs only on `main` after the three jobs pass. It uses the `production` environment and never cancels a running deploy.

## Required GitHub secrets (names only, set in the `production` environment)

`VPS_HOST`, `VPS_USER`, `VPS_PORT`, `VPS_SSH_KEY`, `VPS_KNOWN_HOSTS`, `VPS_WEB_FOLDERS_DIR`.

Create `VPS_KNOWN_HOSTS` once from a trusted terminal with `ssh-keyscan -p <port> <host>` and compare the fingerprint with the server console. The workflow never runs `ssh-keyscan` itself.

## Notes

- Replace the deploy service list in `ci-cd.yml` when the app has other compose service names. The `-migrate` service is added only with `--db`.
- Assumption: the infra repository names the tag variable `<PREFIX>_IMAGE_TAG` and its compose file uses it in the image reference.
- `deploy-web.sh` never runs `docker compose down`, never uses `-v` and only starts the services it receives.
- Shellcheck was not available when this template was written. Run `shellcheck deploy-web.sh` when you can.
