# CI/CD standard

## 1. Purpose

Make every merge to `main` pass quality checks and tests before it is built and deployed, and make deploys safe and reversible.

## 2. Scope

Applies to GitHub Actions workflows in app repositories. VPS parameters and nginx are in `standards/infrastructure.md`. Dockerfile rules are in `standards/docker.md`. Secret policy is in `standards/security.md`. This file is the only owner of deploy job mechanics.

## 3. Mandatory requirements

- `CICD-M01 [D-37]` A repository MUST have one workflow `ci-cd.yml` with the jobs `quality` (ruff, format check, mypy when enabled), `test` (unit and integration, PostgreSQL service when needed, migration check), `build` (Docker build) and `deploy`.
- `CICD-M02 [D-37]` `deploy` MUST run only on `main` and MUST have `needs: [quality, test, build]`. Tests MUST pass before deploy.
- `CICD-M03 [D-37]` Pull requests MUST run `quality`, `test` and a non-pushing build. Push of images MUST happen only on `main`.
- `CICD-M04 [D-38]` Images MUST be tagged `sha-<full commit sha>`. The infra repo selects the version with `<APP>_IMAGE_TAG`.
- `CICD-M05 [D-38]` The deploy MUST record the previous tag for rollback.
- `CICD-M06 [D-39]` The deploy job MUST write the SSH key from a secret into a temp dir (`umask 077`) and remove it in an `always()` step.
- `CICD-M07 [D-39]` The deploy job MUST pin the host key (`VPS_KNOWN_HOSTS`, `StrictHostKeyChecking=yes`). It MUST NOT run `ssh-keyscan` at deploy time.
- `CICD-M08 [D-39]` The deploy job MUST set `concurrency` with `cancel-in-progress: false`, `timeout-minutes` and least-privilege `permissions`.
- `CICD-M09 [D-39]` The remote script MUST use `flock`, validate the sha format, pull, start only the app services with `up -d --no-deps`, check health, and roll back on failure.
- `CICD-M10 [D-39]` Secrets MUST NOT appear in `run:` command text (no `echo '${{ secrets.X }}'` inside an SSH command). Pass them through `env:` or a file.
- `CICD-M11 [D-36]` The deploy job MUST use `environment: production` and the secret names in `INFRA-M08`.
- `CICD-M12 [D-33]` The workflow MUST NOT hide a failed `nginx -t`. See `INFRA-M06`.

## 4. Recommended practices

- `CICD-R01 [D-40]` CI SHOULD run a dependency audit (`pip-audit` or a uv-based audit). Dependabot or an equivalent SHOULD run weekly.
- `CICD-R02 [D-40]` CI or pre-commit SHOULD run secret scanning (gitleaks).
- `CICD-R03 [D-41]` `pre-commit` SHOULD mirror CI checks. See `PY-R03`.
- `CICD-R04 [D-67]` Branch protection SHOULD require the CI check on `main`.
- `CICD-R05 [D-38]` Action versions SHOULD be pinned to a major version or a commit sha.

## 5. Optional practices

- `CICD-O01 [D-38]` A `latest` alias MAY be pushed for compatibility. Deploys MUST still use the `sha-` tag.
- `CICD-O02 [D-38]` An image digest MAY be recorded next to the tag (family-assistant).
- `CICD-O03 [D-37]` A project with a second deliverable (mobile app, TV package) MAY add extra publish workflows (solfeo-exercises, fitstars).

## 6. Anti-patterns

| Anti-pattern | Seen in | Do instead |
|---|---|---|
| `tests.yml` and `build-deploy.yml` as independent workflows, so broken code deploys | most app repos | One workflow with `needs`. |
| `ssh-keyscan` on every run (trust on first use) | several app repos | `VPS_KNOWN_HOSTS`. |
| `cancel-in-progress: true` on deploy | several app repos | `false`. |
| Key written to `~/.ssh/id_rsa` with no cleanup | several app repos | Temp dir plus `always()` removal. |
| `echo '${{ secrets.X }}'` inside an SSH command | portuguese-expenses | `env:` or a file. |
| `nginx -t \|\| true` | web-folders `deploy-vps.yml` | Fail on error. |
| `:latest` only | web-folders shared compose | `sha-` tags. |

## 7. Implementation examples

Workflow skeleton:

```yaml
name: ci-cd
on:
  push: { branches: [main] }
  pull_request:

permissions:
  contents: read

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - run: uv sync --frozen
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run mypy app

  test:
    runs-on: ubuntu-latest
    steps:   # PostgreSQL service: see standards/testing.md
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - run: uv sync --frozen
      - run: uv run pytest --cov=app --cov-report=term-missing

  build:
    runs-on: ubuntu-latest
    permissions: { contents: read, packages: write }
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        if: github.ref == 'refs/heads/main'
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          context: .
          push: ${{ github.ref == 'refs/heads/main' }}
          tags: ghcr.io/${{ github.repository }}:sha-${{ github.sha }}

  deploy:
    if: github.ref == 'refs/heads/main'
    needs: [quality, test, build]
    runs-on: ubuntu-latest
    environment: production
    timeout-minutes: 15
    concurrency: { group: deploy-production, cancel-in-progress: false }
    permissions: { contents: read }
    steps:
      - uses: actions/checkout@v4
      - name: Deploy
        env:
          VPS_HOST: ${{ secrets.VPS_HOST }}
          VPS_USER: ${{ secrets.VPS_USER }}
          VPS_PORT: ${{ secrets.VPS_PORT }}
          VPS_SSH_KEY: ${{ secrets.VPS_SSH_KEY }}
          VPS_KNOWN_HOSTS: ${{ secrets.VPS_KNOWN_HOSTS }}
          VPS_WEB_FOLDERS_DIR: ${{ secrets.VPS_WEB_FOLDERS_DIR }}
          IMAGE_TAG: sha-${{ github.sha }}
        run: bash .github/scripts/deploy.sh
      - name: Remove key
        if: always()
        run: rm -rf "${RUNNER_TEMP}/ssh"
```

`.github/scripts/deploy.sh` (local side):

```bash
#!/usr/bin/env bash
set -euo pipefail
umask 077
dir="${RUNNER_TEMP}/ssh"; mkdir -p "$dir"
printf '%s\n' "$VPS_SSH_KEY" > "$dir/key"
printf '%s\n' "$VPS_KNOWN_HOSTS" > "$dir/known_hosts"
ssh -i "$dir/key" -p "${VPS_PORT:-22}" \
  -o UserKnownHostsFile="$dir/known_hosts" -o StrictHostKeyChecking=yes \
  "$VPS_USER@$VPS_HOST" bash -s -- "$VPS_WEB_FOLDERS_DIR" "$IMAGE_TAG" < .github/scripts/remote-deploy.sh
```

`remote-deploy.sh` (VPS side, shape only):

```bash
#!/usr/bin/env bash
set -euo pipefail
dir="$1"; tag="$2"
[[ "$tag" =~ ^sha-[0-9a-f]{40}$ ]] || { echo "bad tag" >&2; exit 1; }
exec 9>"$dir/.deploy.lock"; flock -n 9 || { echo "deploy running" >&2; exit 1; }
cd "$dir"
prev="$(grep '^MYAPP_IMAGE_TAG=' .env | cut -d= -f2- || true)"
echo "previous=$prev"
sed -i "s/^MYAPP_IMAGE_TAG=.*/MYAPP_IMAGE_TAG=$tag/" .env
docker compose pull myapp myapp-migrate
docker compose up -d --no-deps myapp-migrate myapp
for i in $(seq 1 30); do
  [ "$(docker inspect -f '{{.State.Health.Status}}' myapp 2>/dev/null)" = healthy ] && exit 0
  sleep 5
done
echo "unhealthy, rolling back to $prev" >&2
sed -i "s/^MYAPP_IMAGE_TAG=.*/MYAPP_IMAGE_TAG=$prev/" .env
docker compose up -d --no-deps myapp
exit 1
```

## 8. Validation requirements

- `.github/workflows/ci-cd.yml` exists, and `yq '.jobs.deploy.needs' .github/workflows/ci-cd.yml` lists `quality`, `test`, `build` (`CICD-M02`).
- `grep -n "cancel-in-progress" .github/workflows/ci-cd.yml` shows `false` for deploy (`CICD-M08`).
- `grep -rn "ssh-keyscan\|id_rsa" .github/` returns nothing (`CICD-M06`, `CICD-M07`).
- `grep -rnE "echo .*secrets\." .github/` returns nothing (`CICD-M10`).
- `grep -n "StrictHostKeyChecking=yes" .github/` finds the deploy script (`CICD-M07`).
- `grep -n "if: always()" .github/workflows/ci-cd.yml` finds key cleanup (`CICD-M06`).
- A pull-request run shows no image push (`CICD-M03`).
- `actionlint` passes when installed. `scripts/validate.sh` runs these greps when available.

## 9. Source references

- fitstars: `.github/scripts/deploy-web.sh` (SHA tags, rollback, `VPS_KNOWN_HOSTS`, `environment: production`)
- solfeo-exercises: `.github/workflows/cd.yml`, `ci.yml` (`pip-audit --strict`)
- label-system: SHA tag then `imagetools create :latest`, deploy gated on tests
- family-assistant: digest, deploy gated on tests
- asmt_ase1_pdp: deploy gated on tests
- portuguese-expenses: secret echoed in SSH command (anti-pattern)
- web-folders: `ci-workflow-templates/`, `deploy-vps.yml`
- math-racers: Makefile with trivy, `pip-audit`, local secret hook
- Decisions: D-33, D-36, D-37, D-38, D-39, D-40, D-41, D-67
