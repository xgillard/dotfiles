#!/usr/bin/env bash
# Mutation testing scoped to touched code. Never run on the whole codebase.
# Usage:
#   mutmut v3+: mutate.sh <package.module[.function]>   e.g. mutate.sh orders.pricing.compute_total
#   mutmut v2 : mutate.sh <path/to/module.py>           e.g. mutate.sh src/orders/pricing.py
set -uo pipefail

if [[ $# -ne 1 || "$1" == "-h" || "$1" == "--help" ]]; then
  echo "Usage: $0 <target>" >&2
  echo "  mutmut v3+: <package.module[.function]> (e.g. orders.pricing.compute_total)" >&2
  echo "  mutmut v2 : <path/to/module.py>         (e.g. src/orders/pricing.py)" >&2
  echo "Scope it to the functions you touched; a local run should take a few minutes at most." >&2
  exit 2
fi

cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"

target="$1"
ver_out="$(uv run mutmut --version 2>&1)" || {
  echo "mutmut is not available: ${ver_out}" >&2
  exit 1
}
major="$(printf '%s\n' "${ver_out}" | sed -nE 's/.*[^0-9]([0-9]+)\.[0-9]+.*/\1/p' | head -n1)"

run_rc=0
if [[ -n "${major}" && "${major}" -lt 3 ]]; then
  uv run mutmut run --paths-to-mutate "${target}" || run_rc=$?
else
  [[ "${target}" == *"*" ]] || target="${target}*"
  uv run mutmut run "${target}" || run_rc=$?
fi

echo
echo "==== mutmut results ===="
results_rc=0
uv run mutmut results || results_rc=$?
echo
echo "Kill surviving mutants by strengthening tests. Report justified equivalent mutants and unmutated code."

if [[ "${run_rc}" -ne 0 ]]; then
  exit "${run_rc}"
fi
exit "${results_rc}"
