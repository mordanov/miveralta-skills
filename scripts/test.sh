#!/usr/bin/env bash
# test.sh - self-tests of the platform tooling. Uses only temporary directories.
# Tests: install-skills (safe install, conflict, re-run, uninstall), scaffold (4 variants, structure only),
# validate-docs (negative fixtures must fail). Heavy checks (uv sync, docker) are in scripts/test.sh --full.
# Prerequisites: bash, python3 + PyYAML, perl. For --full: uv.
# Exit codes: 0 pass, 1 failures.
set -uo pipefail  # no -e: failures are counted
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FULL=0; [ "${1:-}" = "--full" ] && FULL=1
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
pass=0; failn=0
t() { # t "name" command...
  local name="$1"; shift
  if "$@" >"$TMP/out.log" 2>&1; then echo "  PASS  $name"; pass=$((pass+1))
  else echo "  FAIL  $name"; sed 's/^/        /' "$TMP/out.log" | tail -8; failn=$((failn+1)); fi
}
tn() { # expects failure
  local name="$1"; shift
  if "$@" >"$TMP/out.log" 2>&1; then echo "  FAIL  $name (expected non-zero exit)"; failn=$((failn+1))
  else echo "  PASS  $name"; pass=$((pass+1)); fi
}

echo "== install-skills"
H="$TMP/claude"
t "install into empty target"      "$ROOT/scripts/install-skills.sh" --target "$H/skills"
t "13 symlinks created"            test "$(find "$H/skills" -maxdepth 1 -type l | wc -l | tr -d ' ')" = 13
t "re-run is idempotent"           "$ROOT/scripts/install-skills.sh" --target "$H/skills"
rm "$H/skills/testing"; mkdir "$H/skills/testing"; echo mine >"$H/skills/testing/SKILL.md"
tn "existing skill is a conflict"  "$ROOT/scripts/install-skills.sh" --target "$H/skills"
t "conflict left untouched"        grep -q '^mine$' "$H/skills/testing/SKILL.md"
t "uninstall keeps foreign skill"  "$ROOT/scripts/install-skills.sh" --target "$H/skills" --uninstall
t "foreign skill still present"    test -f "$H/skills/testing/SKILL.md"
t "uninstall removed own links"    test "$(find "$H/skills" -maxdepth 1 -type l | wc -l | tr -d ' ')" = 0
t "project copy mode"              "$ROOT/scripts/install-skills.sh" --project "$TMP" --copy
t "project copy re-run"            "$ROOT/scripts/install-skills.sh" --project "$TMP" --copy
t "dry-run changes nothing"        bash -c "'$ROOT/scripts/install-skills.sh' --target '$TMP/dry/skills' --dry-run && [ ! -e '$TMP/dry' ]"

echo "== scaffold"
S="$ROOT/scripts/scaffold.sh"
t "python-service (db, public)"    "$S" python-service "$TMP/a" --name demo-api --db --public --domain demo.example.com
t "python-service (plain)"         "$S" python-service "$TMP/c" --name demo-tool
t "telegram-bot (db)"              "$S" telegram-bot "$TMP/b" --name demo-bot --db
t "telegram-bot (plain)"           "$S" telegram-bot "$TMP/d" --name demo-bot2
tn "refuses non-empty target"      "$S" python-service "$TMP/a" --name x
for d in a b c d; do
  tn "no unreplaced tokens in $d" grep -rEl '__APP_(NAME|SLUG|PREFIX)__|__DESCRIPTION__|__DOMAIN__|# \[(db|public)\]' "$TMP/$d"
done
tn "plain app has no db dir"       test -e "$TMP/c/alembic.ini"
tn "plain app has no nginx files"  test -e "$TMP/c/deploy/web-folders/nginx"
tn "plain app has no site entry"   test -e "$TMP/c/deploy/web-folders/sites.snippet.yaml"
t "db app has alembic"             test -e "$TMP/a/alembic.ini"
t "public app has nginx files"     test -d "$TMP/a/deploy/web-folders/nginx" -a -f "$TMP/a/deploy/web-folders/sites.snippet.yaml"
t "scaffolded docs exist"          test -f "$TMP/a/docs/user-guide.md" -a -f "$TMP/a/docs/deployment-administration-guide.md" -a -f "$TMP/a/docs/contribution-guide.md"

echo "== validate-docs"
t "template docs pass (placeholders allowed)" "$ROOT/scripts/validate-docs.sh" --docs-dir "$ROOT/templates/docs" --allow-placeholders
mkdir -p "$TMP/bad"; cp "$ROOT"/templates/docs/*.md "$TMP/bad/"
printf '\n## Extra\n\nWe utilize a token ghp_%s here and it is not possible to say that this sentence is short because it has far more than twenty five words in it.\n' "$(printf 'a%.0s' $(seq 1 36))" >>"$TMP/bad/user-guide.md"
tn "bad docs are rejected"         "$ROOT/scripts/validate-docs.sh" --docs-dir "$TMP/bad" --allow-placeholders
mkdir -p "$TMP/missing"; cp "$ROOT/templates/docs/user-guide.md" "$TMP/missing/"
tn "missing docs are rejected"     "$ROOT/scripts/validate-docs.sh" --docs-dir "$TMP/missing" --allow-placeholders

if [ "$FULL" = 1 ]; then
  echo "== full: uv lock/sync and check.sh in scaffolded apps"
  for d in a b c d; do
    t "check.sh passes in $d" bash -c "cd '$TMP/$d' && uv lock -q && uv sync -q && ./scripts/check.sh"
  done
fi

echo "test: $pass passed, $failn failed"
[ "$failn" = 0 ]
