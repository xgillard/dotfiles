# Engineering Checklist

Copy this list into your plan and tick it as you go. Items marked **[gate]** are verified by a script in `scripts/`; the others are judgement calls you must justify in the final report. See [`references/standards.md`](references/standards.md) for detailed standards.

## A. Before development

- [ ] **Classify the change** using the change matrix in `engineering.instructions.md` (feature / behavior change / bugfix / refactor / docs-chore). If it straddles several rows, split it or apply the strictest.
- [ ] Run `scripts/doctor.sh` once per session; fix missing tools as described in `AGENTS.md`.
- [ ] **Find or write the spec artifact** the matrix requires:
  - [ ] Brownfield area with no spec → draft the baseline spec (touched area only, doubtful behavior marked `OBSERVED (unconfirmed)`) **and** the delta spec together in one pass.
  - [ ] Delta spec created through the OpenSpec workflow, WHAT + WHY stated.
  - [ ] Completeness: inputs/outputs/types, preconditions, error cases, side effects, invariants, gating decision.
  - [ ] Every requirement has an id `[REQ-<DOMAIN>-<NUMBER>]` in its heading.
- [ ] **Gating decision recorded** (flag name/default/cleanup, or written justification; see exemptions in `engineering.instructions.md`). If a flag is needed but undefined: ask, never invent.
- [ ] **Ambiguity check**: spec ambiguous, incomplete or contradicting the request? Interactive → stop and ask. Autonomous → write `ASSUMPTION:` in the spec and remember to report it.
- [ ] **Validation status**: for features and behavior changes, get the user's go-ahead before implementing (peer/tech-lead review only for high-impact changes: architecture, public API/schema contracts, security, cross-module impact). In autonomous mode with no reviewer available, proceed in draft with explicit `ASSUMPTION:` entries.

## B. During development

- [ ] **Tests first, from the spec**: for domain logic/rules/invariants, one `test_prop_req_<domain>_<number>_<rule>` per rule (plain-language docstring/comment; strategies not narrowed to fit the implementation; no vacuous `@given(st.just(...))`).
- [ ] For plumbing, I/O, external/LLM orchestration, or exact-value fixtures where a property does not add value: contract/integration/example tests with `# covers: REQ-… — <why>` on or inside the test function.
- [ ] A property cannot be written because the behavior is under-specified? Fix the spec (escalation rule), don't patch around it in the test.
- [ ] Implement against the spec. Spec wrong/incomplete → **fix the spec first**, then the code.
- [ ] If gated: tests for flag **off** (old behavior unchanged) and flag **on**; gate covers *all* new paths (code, endpoints, jobs, runtime-effective schema/data).
- [ ] Error branches defined in the spec and validation `if`/`match` arms are exercised.
- [ ] **Test integrity**: a failing test is resolved by (1) fixing the code, (2) revising the spec, (3) fixing a provably defective test, in that order. No weakening, `skip`, `xfail`, or coverage loss.
- [ ] Stay in scope: remove dead code and duplication only in what you touch; report anything else instead of changing it.
- [ ] Run `scripts/trace.sh` and the touched tests regularly for fast feedback.

## C. After development (verification)

- [ ] **[gate]** `scripts/check.sh` passes with no failed step (add `--docs` with `DOCS_BUILD_CMD` if `docs/` or docstrings changed). In brownfield repos where pre-existing out-of-scope lint/type failures exist, do **not** edit out-of-scope files silently — report them and verify your touched files are clean.
- [ ] **[gate]** Traceability: every active requirement has a test, no malformed or orphan `test_prop_*`, no detached or unjustified `# covers:`.
- [ ] **[gate]** Coverage floor respected and new/changed lines meet the diff coverage gate (`DIFF_COVER_MIN`, default 90%), with every spec rule, invariant, and error branch covered. Avoid `# pragma: no cover` just to chase 100%; reserve it for genuinely unreachable-by-design code with a one-line reason. The `fail_under` floor was never lowered.
- [ ] **Mutation** on touched pure / non-trivial domain logic: `scripts/mutate.sh <package.module.function>` (skip I/O adapters, glue, generated code, logging/formatting). Kill surviving mutants that expose real domain/invariant gaps; list equivalent or cosmetic survivors and unmutated code in the report.
- [ ] **Test integrity audit**: review `git diff` of the test files: no deleted/loosened assertions, deleted `@example`s, narrowed strategies, new skips.
- [ ] **Independent review** for non-trivial code changes with meaningful behavior, architectural, security, or cross-module impact: when an independent reviewer agent is available, have it review the complete diff using the `code-review` skill. Address actionable findings, then request one focused follow-up review of the fixes. Stop when findings are resolved or explicitly escalated to the user/tech lead; do not loop for subjective agreement. Skip docs-only, formatting-only, and small mechanical changes.
- [ ] **Spec in sync**: canonical spec updated in the same change; no drift between behavior and spec.
- [ ] **Gating audit** (features): flag decision matches the spec, gate coverage total.
- [ ] Project documentation updated in the same change (see `AGENTS.md`).
- [ ] **Final report** written: what changed, assumptions made (`Assumptions to validate`), `TODO(why)` items, surviving/justified mutants, unmutated code, anything not done, checks that could not be run and why.
