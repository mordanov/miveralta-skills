#!/usr/bin/env bash
# install-skills.sh - make the platform Skills available to Claude Code.
#
# Usage:
#   scripts/install-skills.sh                    install globally: symlinks in ~/.claude/skills/
#   scripts/install-skills.sh --project DIR      install for one project: DIR/.claude/skills/
#   scripts/install-skills.sh --project DIR --copy   copy files instead of symlinks (use when the
#                                                    project commits .claude/skills/)
#   Options:
#     --target DIR     explicit skills directory (overrides --project and the global default)
#     --only a,b,c     install only the named Skills
#     --dry-run        print actions, change nothing
#     --uninstall      remove only entries that this script installed (symlinks into this
#                      platform, or identical copies)
#     --relink         replace a dangling symlink whose name matches a platform Skill
#     -h, --help
#
# Safety rules:
#   * An existing file, directory or foreign symlink is NEVER overwritten. It is reported as a CONFLICT.
#   * A correct existing symlink or identical copy is reported as "ok" (safe to re-run).
#   * Nothing outside the target skills directory is modified.
#
# Environment: CLAUDE_HOME overrides ~/.claude for the global target.
# Prerequisites: bash, ln, diff. Exit codes: 0 ok, 1 conflicts found, 2 usage error, 3 no Skills found.
set -euo pipefail

PLATFORM_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC_DIR="$PLATFORM_ROOT/skills"

TARGET=""; PROJECT=""; ONLY=""; DRY=0; UNINSTALL=0; RELINK=0; COPY=0
usage() { sed -n '2,26p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }

while [ $# -gt 0 ]; do
  case "$1" in
    --project) PROJECT="${2:?--project needs a directory}"; shift 2 ;;
    --target) TARGET="${2:?--target needs a directory}"; shift 2 ;;
    --only) ONLY="${2:?--only needs a list}"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    --uninstall) UNINSTALL=1; shift ;;
    --relink) RELINK=1; shift ;;
    --copy) COPY=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "install-skills: unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

if [ -z "$TARGET" ]; then
  if [ -n "$PROJECT" ]; then
    [ -d "$PROJECT" ] || { echo "install-skills: project directory not found: $PROJECT" >&2; exit 2; }
    TARGET="$(cd "$PROJECT" && pwd)/.claude/skills"
  else
    TARGET="${CLAUDE_HOME:-$HOME/.claude}/skills"
  fi
fi

[ -d "$SRC_DIR" ] || { echo "install-skills: no skills directory: $SRC_DIR" >&2; exit 3; }
names=()
for d in "$SRC_DIR"/*/; do
  [ -f "$d/SKILL.md" ] || continue
  n="$(basename "$d")"
  if [ -n "$ONLY" ] && ! printf ',%s,' "$ONLY" | grep -q ",$n,"; then continue; fi
  names+=("$n")
done
[ "${#names[@]}" -gt 0 ] || { echo "install-skills: no Skills found (check --only)" >&2; exit 3; }

run() { if [ "$DRY" = 1 ]; then echo "  [dry-run] $*"; else "$@"; fi; }
resolve() { (cd "$(dirname "$1")" 2>/dev/null && printf '%s/%s' "$(pwd -P)" "$(basename "$1")"); }

echo "platform : $PLATFORM_ROOT"
echo "target   : $TARGET"
[ "$DRY" = 1 ] && echo "mode     : dry-run"
[ "$UNINSTALL" = 1 ] && echo "action   : uninstall" || echo "action   : install ($([ "$COPY" = 1 ] && echo copy || echo symlink))"

conflicts=0; installed=0; ok=0; removed=0
[ "$UNINSTALL" = 1 ] || run mkdir -p "$TARGET"

for n in "${names[@]}"; do
  src="$SRC_DIR/$n"; dest="$TARGET/$n"
  if [ "$UNINSTALL" = 1 ]; then
    if [ -L "$dest" ] && [ "$(resolve "$dest")" = "$(resolve "$dest")" ] && \
       [ "$(cd "$dest" 2>/dev/null && pwd -P || true)" = "$(cd "$src" && pwd -P)" ]; then
      run rm "$dest"; echo "  removed   $n"; removed=$((removed+1))
    elif [ -d "$dest" ] && [ ! -L "$dest" ] && diff -rq "$src" "$dest" >/dev/null 2>&1; then
      run rm -r "$dest"; echo "  removed   $n (identical copy)"; removed=$((removed+1))
    elif [ -e "$dest" ] || [ -L "$dest" ]; then
      echo "  skipped   $n (not installed by this platform)"
    fi
    continue
  fi

  if [ -L "$dest" ]; then
    if [ -d "$dest" ] && [ "$(cd "$dest" && pwd -P)" = "$(cd "$src" && pwd -P)" ] && [ "$COPY" = 0 ]; then
      echo "  ok        $n (already linked)"; ok=$((ok+1)); continue
    fi
    if [ ! -e "$dest" ] && [ "$RELINK" = 1 ]; then
      run rm "$dest"
    else
      echo "  CONFLICT  $n: $dest is a symlink to $(readlink "$dest") (use --relink only for dangling links)"
      conflicts=$((conflicts+1)); continue
    fi
  elif [ -e "$dest" ]; then
    if [ "$COPY" = 1 ] && [ -d "$dest" ] && diff -rq "$src" "$dest" >/dev/null 2>&1; then
      echo "  ok        $n (identical copy)"; ok=$((ok+1)); continue
    fi
    echo "  CONFLICT  $n: $dest already exists and is not managed by this platform"
    conflicts=$((conflicts+1)); continue
  fi

  if [ "$COPY" = 1 ]; then
    run cp -R "$src" "$dest"; echo "  copied    $n"
  else
    run ln -s "$src" "$dest"; echo "  linked    $n"
  fi
  installed=$((installed+1))
done

echo "summary  : installed=$installed ok=$ok removed=$removed conflicts=$conflicts"
if [ "$conflicts" -gt 0 ]; then
  echo "Conflicts were NOT modified. Rename or remove the existing entry yourself, then run again." >&2
  exit 1
fi
exit 0
