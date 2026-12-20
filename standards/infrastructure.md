# Infrastructure standard

## 1. Purpose

Define how apps reach production: the two deployment modes, nginx, TLS, shared VPS parameters, deployment safety, rollback and backups.

## 2. Scope

Applies to the shared VPS infra repository (`web-folders`) and to app repositories that deploy to it or run standalone. Dockerfile and compose detail is in `standards/docker.md`. CI deploy job mechanics are in `standards/cicd.md`. Database provisioning rules are in `standards/database.md`. Secret rules are in `standards/security.md`.

## 3. Mandatory requirements

- `INFRA-M01 [D-30]` A project MUST run in one of two modes. **Shared VPS mode:** the app repo builds and publishes an image, and the infra repo (`web-folders`) runs it. **Standalone mode:** the app runs from its own compose file. Each app MUST stay independently deployable in both modes.
- `INFRA-M02 [D-31]` Changes to shared infrastructure (nginx templates, `sites.yaml`, shared compose) MUST add new files or new entries for the new app only. They MUST be reviewed as a change in the infra repo. A change MUST NOT edit another app's template, volume or service.
- `INFRA-M03 [D-32]` Shared VPS parameters MUST be kept in one place: `config/infrastructure.yaml` (a copy of `config/infrastructure.example.yaml`). It MUST hold names and paths only, never secret values.
- `INFRA-M04 [D-33]` A public app MUST get a `sites.yaml` entry and three nginx templates in the infra repo: `<id>-http`, `<id>-http-redirect`, `<id>-https`.
- `INFRA-M05 [D-33]` Upstreams MUST use dynamic resolution (`resolver 127.0.0.11` plus `set $upstream`).
- `INFRA-M06 [D-33]` `nginx -t` MUST run before every reload. It MUST NOT be followed by `|| true`.
- `INFRA-M07 [D-35]` TLS MUST use Let's Encrypt with certbot webroot, TLS 1.2 and 1.3 only, and automatic renewal. First issuance MUST use the infra repo script. The site serves HTTP until the certificate exists, then redirects.
- `INFRA-M08 [D-36]` Deploy secrets MUST use these GitHub names: `VPS_HOST`, `VPS_USER`, `VPS_PORT` (default 22), `VPS_SSH_KEY`, `VPS_KNOWN_HOSTS`, `VPS_WEB_FOLDERS_DIR`. Deploy jobs MUST use the GitHub Environment `production`.
- `INFRA-M09 [D-28]` Deploys MUST start only the target app services (`up -d --no-deps <svc>`). They MUST NOT restart other services or remove volumes. See `DOCKER-M12`.
- `INFRA-M10 [D-38]` A deploy MUST record the previous image tag so that rollback is possible. Tag rules: `standards/cicd.md`.
- `INFRA-M11 [D-20]` The infra repo MUST create each app's database and role idempotently. See `DB-M06`.
- `INFRA-M12 [D-23]` Every app with data MUST have a backup and restore procedure. See `DB-M09`.

## 4. Recommended practices

- `INFRA-R01 [D-34]` Every HTTPS site SHOULD send `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` (or CSP `frame-ancestors`) and `Referrer-Policy`.
- `INFRA-R02 [D-34]` Login endpoints SHOULD have a `limit_req` rate limit. See also `SEC-R01`.
- `INFRA-R03 [D-34]` Each site SHOULD set its own `client_max_body_size`, not the global 500M.
- `INFRA-R04 [D-23]` A scheduled backup job SHOULD run on the VPS. Open item: web-folders has none.
- `INFRA-R05 [D-38]` After deploy, the pipeline SHOULD check health and roll back on failure. See `CICD-M09`.

## 5. Optional practices

- `INFRA-O01 [D-33]` An internal app MAY have no nginx entry (nginx is optional).
- `INFRA-O02 [D-34]` WebSocket headers (`Upgrade`, `Connection`) MAY be set for sites that need them. Other sites SHOULD NOT have them.
- `INFRA-O03 [D-30]` Standalone mode MAY use its own reverse proxy. Assumption: no inspected repo documents this in detail.

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| `nginx -t \|\| true` in the deploy workflow | `deploy-vps.yml` (web-folders workflows) | Fail the job when the test fails. |
| Hard-coded `/home/deploy/web-folders` in app repos | most app repos | `VPS_WEB_FOLDERS_DIR` (from `config/infrastructure.yaml`). |
| Three variants of the web-folders path | app repos, label-system, web-folders | One source (`INFRA-M03`). |
| No security headers in shared templates | web-folders templates | `INFRA-R01`. Best examples are in solfeo-exercises `deploy/nginx.conf`. |
| Global `client_max_body_size 500M` | web-folders | Per-site size. |
| Unprefixed env names in shared `.env` | poetry-site | `<APP>_` prefix (`PY-M10`). |
| Two compose models side by side | movie-catalog, budget-site | `INFRA-M01`. |

## 7. Implementation examples

`config/infrastructure.yaml` (names and paths only):

```yaml
vps:
  host_secret: VPS_HOST
  user_secret: VPS_USER
  port_secret: VPS_PORT
  ssh_key_secret: VPS_SSH_KEY
  known_hosts_secret: VPS_KNOWN_HOSTS
  web_folders_dir_secret: VPS_WEB_FOLDERS_DIR
  github_environment: production
infra_repo:
  name: web-folders
  sites_manifest: sites.yaml
  nginx_dir: nginx/
mode: shared-vps   # or: standalone
```

`sites.yaml` entry (shape from web-folders, values are placeholders). A public app goes under `sites:`, an app with no domain (bot, worker, internal API) under `workers:` with no `domain` block:

```yaml
sites:
  - id: myapp
    priority: 200
    cert_label: myapp
    domain:
      primary_var: MYAPP_PRIMARY_DOMAIN
      server_names_var: MYAPP_SERVER_NAMES
    db:
      db_var: MYAPP_POSTGRES_DB
      user_var: MYAPP_POSTGRES_USER
      password_var: MYAPP_POSTGRES_PASSWORD
    health_path: /health
    compose_services: [myapp-migrate, myapp]
workers:
  - id: mybot
    db: {db_var: MYBOT_POSTGRES_DB, user_var: MYBOT_POSTGRES_USER, password_var: MYBOT_POSTGRES_PASSWORD}
    compose_services: [mybot]
```

The database variables also go into the `environment:` of `recipes-db` and `db-password-sync`. `db-password-sync` creates the role and database from `sites.yaml`. Every `${VAR:?}` needs a placeholder line in the infra CI step `Validate docker-compose`.

HTTPS template excerpt:

```nginx
server {
  listen 443 ssl;
  http2 on;
  server_name myapp.example.com;
  ssl_protocols TLSv1.2 TLSv1.3;
  client_max_body_size 10m;

  add_header Strict-Transport-Security "max-age=31536000" always;
  add_header X-Content-Type-Options "nosniff" always;
  add_header X-Frame-Options "DENY" always;
  add_header Referrer-Policy "strict-origin-when-cross-origin" always;

  resolver 127.0.0.11 valid=30s;
  set $upstream http://myapp:8000;

  location / {
    proxy_pass $upstream;
    proxy_set_header Host $host;
    proxy_set_header X-Request-ID $request_id;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
}
```

Safe reload:

```bash
docker compose exec nginx nginx -t && docker compose exec nginx nginx -s reload
```

Remote deploy (the safe form; mechanics in `standards/cicd.md`):

```bash
docker compose pull myapp myapp-migrate
docker compose up -d --no-deps myapp-migrate myapp
```

Rollback:

```bash
echo "MYAPP_IMAGE_TAG=sha-<previous>" >> .env.rollback   # taken from the recorded previous tag
docker compose up -d --no-deps myapp
```

## 8. Validation requirements

- `config/infrastructure.yaml` exists and `grep -iE "password|token|BEGIN .*KEY" config/infrastructure.yaml` finds nothing (`INFRA-M03`).
- `sites.yaml` has an entry for the app and `nginx/` has three matching templates (`INFRA-M04`).
- `docker compose exec nginx nginx -t` passes before reload (`INFRA-M06`).
- `grep -rn "nginx -t.*|| true" .github/` returns nothing (`INFRA-M06`).
- `openssl s_client -connect <domain>:443 -tls1_1` fails and `-tls1_2` works (`INFRA-M07`).
- `curl -sI https://<domain>` shows the headers of `INFRA-R01`.
- `git diff --stat` of an infra change lists only new files or new entries for the new app (`INFRA-M02`).
- A deploy log shows the previous tag and a health result (`INFRA-M10`).
- The administration guide shows a dated restore test (`INFRA-M12`).

## 9. Source references

- web-folders: `sites.yaml`, `nginx/start.sh`, `nginx/` templates, `issue-certificates.sh`, `deploy-one-db.sh`, `ADD_NEW_SITE.MD`, `documentation/onboarding.md`, `docker-compose.yaml`
- fitstars: `.github/scripts/deploy-web.sh` (`VPS_KNOWN_HOSTS`, `environment: production`)
- label-system: `VPS_WEB_FOLDERS_DIR` secret
- solfeo-exercises: `deploy/nginx.conf` (security headers)
- math-racers: HSTS. home-resource-consumption: `limit_req`
- movie-catalog, budget-site: standalone and shared compose side by side
- family-archive: `docs/03-infra-improvements.md` (backup planned)
- Decisions: D-20, D-23, D-28, D-30, D-31, D-32, D-33, D-34, D-35, D-36, D-38
