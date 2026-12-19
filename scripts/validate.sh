#!/usr/bin/env bash
# validate.sh - structural validation of the platform (Skills, standards, templates, scripts, docs, links).
# Prerequisites: python3 with PyYAML. Exit codes: 0 pass, 1 failures, 2 environment error.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 -c 'import yaml' 2>/dev/null || { echo "validate: PyYAML is missing (pip install pyyaml)" >&2; exit 2; }
exec python3 -I "$ROOT/scripts/lib/validate_platform.py" "$@"
