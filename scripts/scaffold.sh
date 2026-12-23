#!/usr/bin/env bash
# scaffold.sh - create a new project from a platform template.
#
# Usage:
#   scripts/scaffold.sh <template> <target-dir> --name <app-name> [options]
#
#   template   python-service | telegram-bot
#   --name     kebab-case application name (required), for example "family-budget"
#   --description TEXT   one-line description (default: "TODO describe __APP_NAME__")
#   --python X.Y         Python minor version (default 3.12)
#   --db                 include PostgreSQL support (SQLAlchemy, Alembic, compose service)
#   --public             include public HTTPS files for the shared VPS (nginx templates, sites entry)
#   --domain NAME        primary domain (used with --public)
#   --prefix NAME        UPPER_SNAKE prefix for shared infra env vars (default: derived from --name)
#
# Placeholders replaced in every copied text file:
#   __APP_NAME__ (kebab)  __APP_SLUG__ (snake)  __APP_PREFIX__ (UPPER_SNAKE)
#   __DESCRIPTION__  __PYTHON_VERSION__  __DOMAIN__  __PLATFORM_YEAR__
# Conditional blocks:
#   * A line that ends with "# [db]" is kept (marker removed) with --db, else deleted.
#   * A line that ends with "# [public]" is kept with --public, else deleted.
#   * Files under a directory named "__db__" or "__public__" are copied (directory name
#     removed from the path) only when the matching flag is set.
# Extra files added to every project:
#   templates/github-actions/ci-cd.yml      -> .github/workflows/ci-cd.yml
#   templates/github-actions/deploy-web.sh  -> .github/scripts/deploy-web.sh
#   templates/github-actions/dependabot.yml -> .github/dependabot.yml
#   templates/docs/*.md                     -> docs/
#
# Prerequisites: bash, perl, rsync is NOT needed. Safe: refuses to write into a non-empty target.
# Exit codes: 0 ok, 2 usage error, 3 target not empty, 4 missing template.
set -euo pipefail

PLATFORM_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

die() { printf 'scaffold: %s\n' "$2" >&2; exit "$1"; }

[ $# -ge 2 ] || die 2 "usage: scaffold.sh <template> <target-dir> --name <app-name> [--db] [--public --domain D]"
TEMPLATE="$1"; TARGET="$2"; shift 2

NAME=""; DESC=""; PYV="3.12"; DB=0; PUBLIC=0; DOMAIN="app.example.com"; PREFIX=""
while [ $# -gt 0 ]; do
  case "$1" in
    --name) NAME="${2:?--name needs a value}"; shift 2 ;;
    --description) DESC="${2:?}"; shift 2 ;;
    --python) PYV="${2:?}"; shift 2 ;;
    --db) DB=1; shift ;;
    --public) PUBLIC=1; shift ;;
    --domain) DOMAIN="${2:?}"; shift 2 ;;
    --prefix) PREFIX="${2:?}"; shift 2 ;;
    *) die 2 "unknown option: $1" ;;
  esac
done

[ -n "$NAME" ] || die 2 "--name is required"
printf '%s' "$NAME" | grep -Eq '^[a-z][a-z0-9]*(-[a-z0-9]+)*$' || die 2 "--name must be kebab-case: $NAME"
printf '%s' "$PYV" | grep -Eq '^3\.[0-9]{1,2}$' || die 2 "--python must look like 3.12"

SRC="$PLATFORM_ROOT/templates/$TEMPLATE"
[ -d "$SRC" ] || die 4 "template not found: $SRC"

if [ -e "$TARGET" ] && [ -n "$(ls -A "$TARGET" 2>/dev/null)" ]; then
  die 3 "target exists and is not empty: $TARGET"
fi
mkdir -p "$TARGET"

SLUG="${NAME//-/_}"
[ -n "$PREFIX" ] || PREFIX="$(printf '%s' "$SLUG" | tr '[:lower:]' '[:upper:]')"
[ -n "$DESC" ] || DESC="TODO describe $NAME"

copy_tree() { # copy_tree <srcdir> <dstdir>
  local src="$1" dst="$2" f rel out
  while IFS= read -r -d '' f; do
    rel="${f#"$src"/}"
    case "/$rel" in
      */__db__/*) [ "$DB" = 1 ] || continue; rel="${rel//__db__\//}" ;;
    esac
    case "/$rel" in
      */__public__/*) [ "$PUBLIC" = 1 ] || continue; rel="${rel//__public__\//}" ;;
    esac
    rel="${rel//__APP_SLUG__/$SLUG}"; out="$dst/${rel//__APP_NAME__/$NAME}"
    mkdir -p "$(dirname "$out")"
    cp -p "$f" "$out"
  done < <(find "$src" -type f ! -name '.DS_Store' ! -path '*/__pycache__/*' -print0)
}

copy_tree "$SRC" "$TARGET"

copy_one() { # copy_one <platform-relative-src> <target-relative-dst>
  [ -f "$PLATFORM_ROOT/$1" ] || return 0
  mkdir -p "$(dirname "$TARGET/$2")"
  cp -p "$PLATFORM_ROOT/$1" "$TARGET/$2"
}
copy_one templates/github-actions/ci-cd.yml .github/workflows/ci-cd.yml
copy_one templates/github-actions/deploy-web.sh .github/scripts/deploy-web.sh
copy_one templates/github-actions/dependabot.yml .github/dependabot.yml
for d in user-guide deployment-administration-guide contribution-guide glossary decision-log; do
  copy_one "templates/docs/$d.md" "docs/$d.md"
done

# Text substitution and conditional lines.
export APP_NAME="$NAME" APP_SLUG="$SLUG" APP_PREFIX="$PREFIX" APP_DESC="$DESC" APP_PY="$PYV" APP_DOMAIN="$DOMAIN" \
       APP_DB="$DB" APP_PUBLIC="$PUBLIC" APP_YEAR="$(date +%Y)"
while IFS= read -r -d '' f; do
  grep -Iq . "$f" 2>/dev/null || continue   # skip binary and empty files
  perl -i -ne '
    my ($db,$pub)=($ENV{APP_DB},$ENV{APP_PUBLIC});
    if (/\s*# \[db\]\s*$/)     { next unless $db;  s/\s*# \[db\]\s*$/\n/; }
    if (/\s*# \[public\]\s*$/) { next unless $pub; s/\s*# \[public\]\s*$/\n/; }
    s/__APP_NAME__/$ENV{APP_NAME}/g; s/__APP_SLUG__/$ENV{APP_SLUG}/g; s/__APP_PREFIX__/$ENV{APP_PREFIX}/g;
    s/__DESCRIPTION__/$ENV{APP_DESC}/g; s/__PYTHON_VERSION__/$ENV{APP_PY}/g; s/__DOMAIN__/$ENV{APP_DOMAIN}/g;
    s/__PLATFORM_YEAR__/$ENV{APP_YEAR}/g;
    print;' "$f"
done < <(find "$TARGET" -type f -print0)

[ -f "$TARGET/.github/scripts/deploy-web.sh" ] && chmod +x "$TARGET/.github/scripts/deploy-web.sh"
find "$TARGET" -type f -name '*.sh' -exec chmod +x {} +

printf 'scaffold: created %s from %s (db=%s public=%s)\n' "$TARGET" "$TEMPLATE" "$DB" "$PUBLIC"
printf 'next: cd %s && uv lock && uv sync && ./scripts/check.sh\n' "$TARGET"
