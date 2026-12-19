# Bootstrap checklist

Mark each item done, skipped (with reason) or failed. Do not claim a check passed if it was not run.

## Before
- [ ] Platform root resolved. `<platform>/scripts/scaffold.sh` exists and is executable.
- [ ] Answers collected (see `questions.md`). Target directory empty or absent.

## Scaffold
- [ ] `scaffold.sh` exit code 0. Flags match the answers (`--db`, `--public --domain` only when asked).
- [ ] No unrequested component exists (no database files without `--db`, no nginx files without `--public`).
- [ ] No placeholder left: `grep -rn "__APP_" <target>` returns nothing.

## Dependencies
- [ ] `uv lock && uv sync` succeeded. `uv.lock` exists (D-02).

## Project files
- [ ] `CLAUDE.md` filled: purpose, stack, real commands, structure, hard rules, standards links (D-66).
- [ ] `.env.example` has names only. `.gitignore` has the secret patterns (D-42).
- [ ] `.github/workflows/ci-cd.yml` present (D-37).
- [ ] Three docs exist in `docs/` (D-62).

## Hand-offs done (only for chosen components)
- [ ] postgres-integration
- [ ] nginx-integration
- [ ] vps-deployment / cicd-setup
- [ ] telegram-bot-development
- [ ] internationalization
- [ ] technical-documentation

## Validation
- [ ] `./scripts/check.sh` in the new project (ruff, format, mypy, tests).
- [ ] `<platform>/scripts/validate.sh <target>`.
- [ ] `<platform>/scripts/validate-docs.sh <target>`.
- [ ] `git status` shows no secret file.

## Report
- [ ] Answers, commands, real exit codes, skipped items, open items.
