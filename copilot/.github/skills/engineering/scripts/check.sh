#!/usr/bin/env bash
# Full compliance gate. Runs every step, prints a summary, exits non-zero if any step failed.
# Usage: check.sh [--docs] [--base <branch>] [--allow-missing-base]
# Env:   BASE_BRANCH (default origin/main), DIFF_COVER_MIN (default 90), DOCS_BUILD_CMD (required with --docs)
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_BRANCH="${BASE_BRANCH:-origin/main}"
DIFF_COVER_MIN="${DIFF_COVER_MIN:-90}"
DOCS_BUILD_CMD="${DOCS_BUILD_CMD:-}"
WITH_DOCS=0
ALLOW_MISSING_BASE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --docs) WITH_DOCS=1 ;;
    --base) BASE_BRANCH="${2:?--base needs a branch}"; shift ;;
    --allow-missing-base) ALLOW_MISSING_BASE=1 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
  shift
done

cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"

COV_XML="$(mktemp "${TMPDIR:-/tmp}/coverage.XXXXXX.xml")"
cleanup() {
  rm -f "${COV_XML}"
}
trap cleanup EXIT

failed=()
summary=()

step() {
  local name="$1"; shift
  echo
  echo "==> ${name}: $*"
  if "$@"; then
    summary+=("PASS  ${name}")
  else
    summary+=("FAIL  ${name}")
    failed+=("${name}")
  fi
}

fail_step() {
  local name="$1"
  local reason="$2"
  echo
  echo "==> ${name}: FAILED (${reason})" >&2
  summary+=("FAIL  ${name} (${reason})")
  failed+=("${name}")
}

skip() {
  echo
  echo "==> $1: skipped ($2)"
  summary+=("SKIP  $1 ($2)")
}

step "format"  uv run ruff format --check
step "lint"    uv run ruff check
step "types"   uv run ty check
step "tests"   uv run pytest --cov --cov-branch "--cov-report=xml:${COV_XML}"

if [[ ! -s "${COV_XML}" ]]; then
  fail_step "diff-coverage" "coverage XML not produced (tests failed?)"
elif ! git rev-parse --verify --quiet "${BASE_BRANCH}" >/dev/null; then
  if [[ "${ALLOW_MISSING_BASE}" -eq 1 ]]; then
    skip "diff-coverage" "base branch ${BASE_BRANCH} not found (--allow-missing-base)"
  else
    fail_step "diff-coverage" "base branch ${BASE_BRANCH} not found; run 'git fetch' or pass --base <ref>"
  fi
else
  step "diff-coverage" uv run diff-cover "${COV_XML}" --compare-branch="${BASE_BRANCH}" --fail-under="${DIFF_COVER_MIN}"
fi

step "traceability" "${HERE}/trace.sh"

if [[ "${WITH_DOCS}" -eq 1 ]]; then
  if [[ -z "${DOCS_BUILD_CMD}" ]]; then
    fail_step "docs-build" "DOCS_BUILD_CMD is not set (see AGENTS.md for this repo's docs build command)"
  else
    step "docs-build" bash -c "${DOCS_BUILD_CMD}"
  fi
else
  skip "docs-build" "pass --docs (with DOCS_BUILD_CMD) if docs/ or docstrings changed"
fi

echo
echo "==== Summary ===="
printf '%s\n' "${summary[@]}"
echo "Reminder: mutation testing on touched domain logic is not part of this gate — run mutate.sh."

if [[ ${#failed[@]} -gt 0 ]]; then
  echo "RESULT: FAILED (${failed[*]})"
  exit 1
fi
echo "RESULT: OK"
