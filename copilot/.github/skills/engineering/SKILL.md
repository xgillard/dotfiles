---
name: engineering
description: Checklist and executable checks for the project's engineering workflow (spec-driven development, feature gating, property-based tests, traceability, coverage, mutation testing, test integrity, Definition of Done). Use before starting any code, spec or test change, while developing, and before declaring a task finished or opening a merge request.
---

# Engineering workflow

Use this skill for **every change** that touches code, specs or tests:

- **Checklist (Before / During / After)**: read and follow [`CHECKLIST.md`](CHECKLIST.md) for every change.
- **Detailed standards**: read [`references/standards.md`](references/standards.md) when the checklist points there.
- **Verification scripts**: run from the **repository root** (`scripts/` next to this file). Tools live in the project's dev dependency group (`ruff ty pytest pytest-cov hypothesis mutmut diff-cover commitizen`); never install them individually or globally.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/doctor.sh` | Print the version of every required tool; fail if one is missing |
| `scripts/check.sh [--docs] [--base <branch>] [--allow-missing-base]` | **Full gate**: format check → lint → ty → pytest with branch coverage → diff coverage → spec traceability (→ docs build with `--docs`). Runs every step, prints a summary, exits non-zero if any step failed |
| `scripts/trace.sh` | Spec ↔ test traceability only (wraps `check_spec_traceability.py`) |
| `scripts/mutate.sh <package.module[.function]>` | Mutation testing scoped to touched code, then `mutmut results` |
| `scripts/check_spec_traceability.py` | Implementation of the traceability check (`--root PATH`) |

Environment knobs for `check.sh`: `BASE_BRANCH` (default `origin/main`), `DIFF_COVER_MIN` (default `90`), `DOCS_BUILD_CMD` (required when `--docs` is passed; see the repository's `AGENTS.md` for the project-specific command).

## Interpreting failures

| Failing step | Meaning | Do |
|---|---|---|
| format | Code not formatted | `uv run ruff format`, re-run |
| lint / ty | Rule or type violation | Fix the cause. Targeted suppression only with the rule code + one-line reason; never disable a rule globally |
| pytest | Test fails | Apply the test-integrity resolution order. Never weaken the test |
| diff-coverage | Base branch missing or changed lines uncovered | Fetch base branch / pass `--base <ref>`, or add tests for uncovered rules/branches; never lower the floor |
| traceability | Gap, orphan, malformed `test_prop_*`, duplicate id, or detached/unjustified `# covers:` | Add the missing test, fix the function name/id, attach `# covers:` to a test function with a reason, or fix the spec heading |
| mutation | Surviving mutant | Strengthen the test; justify only true equivalents |

## Definition of Done

1. OpenSpec change (proposal + delta specs) created and validated per the change matrix (user approval, peer review if high-impact, or draft in autonomous mode).
2. Change applied (`openspec` CLI or `/openspec-apply`); deviations resolved spec-first.
3. All property and example/integration tests pass, including hypothesis regressions.
4. Flag coverage total (where gated), verified by tests.
5. `scripts/check.sh` green (format, lint, types, tests, branch coverage, diff coverage, traceability).
6. Mutation testing on touched pure / non-trivial domain logic shows no unjustified survivors on business rules/invariants.
7. CI green (tests blocking, mutation advisory) and change archived (`openspec` CLI or `/openspec-archive`).
