#!/usr/bin/env bash
# Hermes-Session-Starter — the project's oracle. Runs every test, fails loud (PROJECT_RULES, Verification).
# /usr/bin/python3 on purpose: `python3` on this VM is the Hermes venv.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PY:-/usr/bin/python3}"
for t in tests/test_*.py; do
  echo "== $t"
  "$PY" "$t"
done
echo "ALL_ORACLES_OK"
