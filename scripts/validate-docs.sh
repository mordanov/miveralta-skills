#!/usr/bin/env bash
# validate-docs.sh - check a project's three documents (see standards/documentation.md).
#
# Usage: scripts/validate-docs.sh [project-dir] [--docs-dir DIR] [--allow-placeholders] [--max-warnings N]
#   project-dir   defaults to the current directory
#
# Prerequisites: python3 with PyYAML is NOT needed here; only the Python standard library.
# Checks: documents and sections exist, links resolve, no secrets, glossary terms, topic separation,
# and a SUBSET of STE rules (sentence length, contractions, banned words).
# This is not an ASD-STE100 compliance check. Official Issue 9 was not available (decision D-64).
# Exit codes: 0 pass, 1 failures found, 2 usage error or python3 missing.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
command -v python3 >/dev/null 2>&1 || { echo "validate-docs: python3 is required" >&2; exit 2; }
exec python3 "$HERE/lib/validate_docs.py" "$@"
