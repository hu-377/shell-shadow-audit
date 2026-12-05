#!/usr/bin/env bash
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "=== shadowed home ==="
python -m shell_shadow scan "$ROOT/examples/shadowed_home" --path "/usr/bin:/bin" || true

echo
echo "=== clean home ==="
python -m shell_shadow scan "$ROOT/examples/clean_home" --path "/usr/bin:/bin" || true
