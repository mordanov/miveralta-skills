# Review checklist

Standards are under `<platform>/standards/`. D-xx are in `<platform>/research/decisions-and-rationale.md`. Skip areas the change does not touch.

## Architecture
- [ ] Layering api -> services -> repositories; no business logic in routers; services free of FastAPI (D-05).
- [ ] One deployable app; no unrequested microservice, database, nginx or worker.
- [ ] Optional components added only when the project asked for them (D-16, D-33, D-50).

## Quality
- [ ] ruff and mypy pass; Python version consistent in pyproject, CI, Docker (D-01, D-03, D-04).
- [ ] `uv.lock` updated with dependency changes (D-02).
- [ ] Settings through `Settings`; no `os.environ` elsewhere; new variables in `.env.example` (D-06).
- [ ] No blocking I/O in async code (D-10).

## Security
- [ ] No secret, key or token in the diff or in tracked files (D-42). Compose secrets use `${VAR:?}` (D-26).
- [ ] No default or weak secret; fail closed (D-06). Passwords hashed with argon2id or bcrypt (D-44).
- [ ] JWT with PyJWT, cookie flags, CORS list without `*` plus credentials (D-45, D-46).
- [ ] Uploads and outbound fetches validated (D-47). No docker.sock mount or published DB port (D-49).
- [ ] Bot allow-list fails closed (D-57).

## Errors and logging
- [ ] Stable error codes; no exception text to users (D-09).
- [ ] No secrets in logs; structured logs to stdout (D-08).
- [ ] Bot has a global error handler (D-56).

## Tests
- [ ] New logic has tests; unit and integration markers used (D-11).
- [ ] Database tests use real PostgreSQL and the `_test` guard (D-12).
- [ ] External systems mocked; no network in tests.
- [ ] No coverage gate added without a recorded reason (D-13). No coverage-chasing tests.

## Database changes
- [ ] Alembic migration present, named `NNNN_description`, one change each (D-18).
- [ ] No `create_all`, startup DDL, or migration in `CMD` (D-17, D-19).
- [ ] Destructive change has backup and rollback note. Migration tested on an empty database (D-14).
- [ ] Health ready checks the database (D-22).

## Deployment impact
- [ ] Dockerfile rules: non-root, pinned base, healthcheck, no `--reload` (D-24, D-25).
- [ ] Shared-VPS project has `ci-cd.yml`, `deploy-web.sh` and `deploy/web-folders/`. A missing pipeline is High (D-30, D-37).
- [ ] Every image and service of the app is built and deployed, with one tag variable (D-38).
- [ ] CI: deploy `needs` quality, test and build (D-37). Image tag `sha-` (D-38). Deploy script rules (D-39).
- [ ] Infra change adds new entries only; no other app touched (D-31). `nginx -t` gate (D-33).
- [ ] No `down -v` or prune of volumes (D-28).

## Documentation
- [ ] The three documents updated for behaviour, config or ops change; one owner per topic (D-62).
- [ ] `validate-docs.sh` passes; compliance claim limited to the checked subset (D-63, D-64).
- [ ] Decision recorded in `docs/decision-log.md` when a standard is overridden (D-68, D-72).

## Compatibility with existing projects
- [ ] No forced rewrite of working legacy code; legacy gaps listed as Low or recommended.
- [ ] `.specify/`, `specs/`, existing `CLAUDE.md` not overwritten (D-69).
