#!/usr/bin/env bash
# Print the version of every tool required by the harness; exit non-zero if one is missing.
# Uses `uv run --no-sync` so this script is purely diagnostic and never mutates the venv.
set -uo pipefail

cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"

missing=0
probe() {
  local label="$1"; shift
  if out="$("$@" 2>&1)"; then
    printf '%-12s %s\n' "${label}" "$(head -n1 <<<"${out}")"
  else
    printf '%-12s MISSING (%s)\n' "${label}" "$*"
    missing=1
  fi
}

probe uv          uv --version
probe ruff        uv run --no-sync ruff --version
probe ty          uv run --no-sync ty --version
probe pytest      uv run --no-sync pytest --version
probe pytest-cov  uv run --no-sync python -c "import pytest_cov; print(pytest_cov.__version__)"
probe hypothesis  uv run --no-sync python -c "import hypothesis; print(hypothesis.__version__)"
probe mutmut      uv run --no-sync mutmut --version
probe diff-cover  uv run --no-sync diff-cover --version
probe cz          uv run --no-sync cz version
probe openspec    openspec --version

if [[ "${missing}" -ne 0 ]]; then
  echo
  echo "Some tools are missing. Run 'uv sync' (see 'Environment setup' in AGENTS.md); ask before installing anything not listed there."
  exit 1
fi
