---
name: cicd-setup
description: Sets up or repairs the single GitHub Actions workflow ci-cd.yml for a platform app - quality, test, build and deploy jobs with deploy gated on tests, sha-tagged images, production environment, concurrency, least-privilege permissions, failure handling, dependency audit and Dependabot. Use when the user says "add CI", "set up GitHub Actions", "tests must pass before deploy", "pipeline deployed broken code", "add the deploy job", or "image tagging and rollback".
---

# cicd-setup

**Platform root.** Find the platform root: resolve the real path of this skill directory (`readlink -f` of the directory that contains this SKILL.md) and go up two levels; paths written as `<platform>/…` are relative to that root.

Rules: `<platform>/standards/cicd.md` and `security.md`. Template: `<platform>/templates/github-actions/ci-cd.yml` (plus `deploy-web.sh`, `dependabot.yml`).

## When to use
- Creating, fixing or reviewing the project's GitHub Actions pipeline.

## When NOT to use
- Server-side deploy behaviour and infra-repo changes (handled in vps-deployment, see hand-offs).

## Inputs to collect
- Deployment mode (shared VPS or standalone). Decide it from signals as in `project-bootstrap`; do not leave the pipeline without a deploy job in a shared-VPS project.
- PostgreSQL used?, Python version, default branch, image registry (default GHCR), image owner (from `git remote get-url origin`, never a placeholder).
- Number of images and compose services (one image is the default; see multi-image).

## Procedure
1. Use the template. Keep ONE workflow `ci-cd.yml` (D-37). Replace separate `tests.yml` + `build-deploy.yml` pairs that let broken code deploy.
2. Jobs: `quality` (ruff check, ruff format --check, mypy), `test` (unit and integration; PostgreSQL service container only when the app uses it; migration check), `build` (Docker build; push only on `main`), `deploy` (only on `main`, `needs: [quality, test, build]`). Pull requests run quality, test and a non-pushing build.
3. Python version equals `pyproject.toml` and Dockerfile (D-01). Use `uv sync --frozen`.
4. Images: tag `sha-<full commit sha>`; `latest` alias optional; the infra repo selects the version with `<APP>_IMAGE_TAG`; record the previous tag for rollback (D-38).
5. Deploy job (D-39): environment `production`; secrets `VPS_HOST`, `VPS_USER`, `VPS_PORT`, `VPS_SSH_KEY`, `VPS_KNOWN_HOSTS`, `VPS_WEB_FOLDERS_DIR` (D-36); key written to a temp dir with `umask 077` and removed in an `always()` step; pinned host key with `StrictHostKeyChecking=yes`; `concurrency` with `cancel-in-progress: false`; `timeout-minutes`; least-privilege `permissions`. Never place secrets inside `run:` command text; pass them as env.
5a. Several images or services (own frontend, sidecar, one-shot jobs): follow `references/multi-image-apps.md`. One build matrix entry per image, the same `sha-` tag for all, ONE tag variable, and every service of the app in the deploy command in start order.
5b. A workflow from a sibling repository is a reference for structure only (matrix, service list). Never copy its anti-patterns: `ssh-keyscan`, `~/.ssh/id_rsa`, `:latest` only, `cancel-in-progress: true` on deploy, tests that do not gate deploy, a hard-coded infra path.
6. Standalone mode: omit the deploy job unless the user supplies a target.
7. Recommended (D-40, D-41): `pip-audit`, weekly Dependabot, secret scan, pre-commit mirroring CI.
8. Failure handling: failed gate stops deploy; failed deploy triggers the rollback in the remote script and the job fails; never mask with `|| true`.
9. Validate (below). Do not push or trigger a run unless the user asks.

## Decision points
- Writing the workflow does not need the infra repo and is not a deployment. Do not wait for infra access; the first deploy fails until the infra change exists, and the docs must say so.
- No PostgreSQL: remove the service container and migration step.
- Branch protection requiring the CI check is a recommendation (D-67); tell the user, do not change repo settings.

## Rules that matter most
- Tests pass before deploy (D-37). Never `ssh-keyscan` on each run. Never `cancel-in-progress: true` on deploy. Never print keys.

## Validation
```
<platform>/scripts/validate.sh <project>
python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/ci-cd.yml'))"
```
Use `actionlint` if installed. Say which tools were not available.

## Hand-offs
Hand-offs: vps-deployment (server-side deploy script, secret names, infra-repo change).
