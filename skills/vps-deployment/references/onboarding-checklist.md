# New-app onboarding checklist (infra repo)

Names and paths come from `<platform>/config/infrastructure.yaml`. Add only new entries. Never edit another app's entries.

## In the app repository
- [ ] `ci-cd.yml` deploy job uses secrets `VPS_HOST`, `VPS_USER`, `VPS_PORT`, `VPS_SSH_KEY`, `VPS_KNOWN_HOSTS`, `VPS_WEB_FOLDERS_DIR` and environment `production`.
- [ ] Image pushed as `sha-<full sha>`.
- [ ] `deploy/web-folders/` holds the compose snippet, optional sites snippet and nginx templates.
- [ ] `.env.example` lists names only.

## In the infra repository (new entries only)
- [ ] Compose service `<app>` with `image: ...:${<APP>_IMAGE_TAG:?}`, `restart: unless-stopped`, healthcheck, `expose` (no `ports`), log rotation.
- [ ] Env mapping `<APP>_X` -> `X` inside the service. Prefix is unique across the shared `.env`.
- [ ] Optional `<app>-migrate` one-shot service, `service_completed_successfully`.
- [ ] Compose edit is additive only: new services in `services:`; `<APP>_POSTGRES_*` in `recipes-db` and `db-password-sync`.
- [ ] No secret or password has a default value (`${VAR:?}` only), including `<APP>_POSTGRES_PASSWORD`.
- [ ] `sites.yaml` entry (`workers:` when there is no public domain) so `db-password-sync` creates the role and database.
- [ ] Infra `.github/workflows/deploy-vps.yml`: one placeholder line per `${VAR:?}` (including `<APP>_IMAGE_TAG`).
- [ ] `.env.example` in the infra repo lists the new names; the VPS `.env` has all `${VAR:?}` values before merge.
- [ ] Optional database: `<app>` / `<app>_user`, variables `<APP>_POSTGRES_*`. Not superuser, no CREATEDB.
- [ ] `sites.yaml` `id` is kebab-case and equals the template file prefix; `priority` is the next free number.
- [ ] Optional public site: `sites.yaml` entry, templates `<id>-http`, `<id>-http-redirect`, `<id>-https`.
- [ ] `<APP>_*` values added to the VPS `.env` by the user (mode 0600). Not by this skill, not in chat.

## Multi-image or multi-service apps
- [ ] Every compose service of the app is either in the infra change or deliberately dropped (own database service, dev-only services). The reason is in the project decision log.
- [ ] All services use the one `<APP>_IMAGE_TAG`; service names carry the `<app>-` prefix and are unique in the shared stack.
- [ ] The deploy command lists the services in start order: one-shot jobs, backends and sidecars, then the proxy target.
- [ ] A sidecar without authentication is documented as reachable by other apps on the shared network.
- [ ] Upstream names in nginx templates match the infra service names, not the local compose names.

## Infra tests (run before you commit the infra change)
- [ ] Run the infra repository tests (for web-folders: `python3 -m pytest tests/postgres-migration -q`). They hard-code the number of application databases (`PLAN target database count=N`). A new app with a `db:` block raises N by one: update the number in the same change.
- [ ] Run the infra compose validation with the CI placeholder values (not the real `.env`). A typo in any service breaks `docker compose config` for the whole file.

## Before the first deploy
- [ ] `docker compose config -q` passes in the infra repo (temporary env file with dummy values, not the real `.env`).
- [ ] `nginx -t` passes (public apps).
- [ ] DNS for the domain points to the VPS (public apps); certificate issued with the infra script.

## After deploy
- [ ] Health endpoint OK. Container `healthy`.
- [ ] Previous image tag recorded for rollback.
- [ ] Other apps still running (`docker compose ps`, read-only).
- [ ] Deployment guide updated (`docs/deployment-administration-guide.md`).
