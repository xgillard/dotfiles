#!/usr/bin/env bash
# Spec <-> test traceability: every requirement id has a test, every test_prop_* maps to a requirement.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "${ROOT}"

exec uv run python "${HERE}/check_spec_traceability.py" --root "${ROOT}" "$@"
