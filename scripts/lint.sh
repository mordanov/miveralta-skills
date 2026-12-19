#!/usr/bin/env bash
# lint.sh - lint the platform repository itself: shell syntax, shellcheck (if installed),
# YAML syntax, Python syntax. Skipped tools are reported, never silently ignored.
# Prerequisites: bash, python3 + PyYAML. Optional: shellcheck, ruff.
# Exit codes: 0 pass, 1 findings.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
rc=0

echo "== bash -n"
while IFS= read -r f; do
  bash -n "$f" || { echo "  FAIL $f"; rc=1; }
done < <(find scripts templates -name '*.sh' -type f | sort)

echo "== shellcheck"
if command -v shellcheck >/dev/null 2>&1; then
  find scripts templates -name '*.sh' -type f -print0 | xargs -0 shellcheck -S warning || rc=1
else
  echo "  SKIPPED: shellcheck is not installed"
fi

echo "== YAML syntax (templates with markers are checked by validate.sh)"
python3 -I - <<'PY' || rc=1
import sys, re, pathlib, yaml
bad = 0
for p in sorted(pathlib.Path(".").rglob("*")):
    if p.suffix not in (".yml", ".yaml") or ".git" in p.parts or "templates" in p.parts:
        continue
    try:
        list(yaml.safe_load_all(p.read_text()))
    except yaml.YAMLError as e:
        print(f"  FAIL {p}: {str(e).splitlines()[0]}"); bad = 1
sys.exit(bad)
PY

echo "== Python"
if command -v ruff >/dev/null 2>&1; then
  ruff check scripts/lib --select E,F --ignore E501 || rc=1
else
  python3 -I -m py_compile scripts/lib/*.py && echo "  ok (py_compile; ruff not installed)" || rc=1
fi

[ "$rc" = 0 ] && echo "lint: pass" || echo "lint: FAILURES"
exit "$rc"
