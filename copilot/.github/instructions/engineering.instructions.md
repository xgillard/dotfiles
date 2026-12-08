---
description: Non-negotiable engineering rules — spec-driven development, escalation, feature gating, test integrity.
applyTo: "**/*"
# No `paths:` on purpose: Claude Code loads a rule without `paths` unconditionally (= always on, like applyTo "**/*").
---

> **Mandatory:** before starting any change that touches code, specs or tests, load the `engineering` skill and follow its checklist (Before → During → After). Never declare a task finished without running its verification scripts. If you cannot load the skill, say so instead of relying on memory.

## Escalation and autonomy

- **Interactive (default)**: when a spec is ambiguous, incomplete, or contradicts the request, **stop and ask**. Do not implement on a guess.
- **Autonomous** (only when the user explicitly says so): proceed on an assumption, but write it in the spec (`## Assumptions`, `ASSUMPTION: <statement> — <reason>`) and list it in the final report under "Assumptions to validate".
- Missing rationale is never invented: interactive → ask; autonomous → write `TODO(why): <question>` in the doc/spec and list it in the final report.

## Specs

- The spec is the durable asset; code is derived from it. **Every change starts from the spec**, at a depth proportional to its type. Code follows the spec, never the reverse.
- A spec states **WHAT** and **WHY** (traced to a requirement, user story or business constraint). It is complete when someone who did not write it could reimplement the feature with identical observable behavior: inputs/outputs/types, preconditions, error cases, side effects and state transitions, invariants, and the feature-gating decision.
- Each requirement has a stable id, written in its heading: `### Requirement: [REQ-ORDERS-012] ...` (domain may contain hyphens, e.g. `REQ-USER-AUTH-001`).
- Workflow and layout are owned by **OpenSpec** (`openspec/specs/`, `openspec/changes/`, propose → apply → archive, via the `openspec` CLI or agent slash commands when available). No parallel specs tree.
- **Spec validation is proportional to impact** (avoid blocking day-to-day work on asynchronous review):
  - *Standard feature / behavior change*: the **user driving the session** approves the proposal/delta before implementation (a quick "go" suffices).
  - *High-impact change* (new architecture, public API/schema contract change, security, or cross-module impact): require **peer / tech-lead review** before implementation.
  - *Autonomous mode* (no human reviewer available): write the spec and implement in draft on the branch with explicit `ASSUMPTION:` entries; spec and code are reviewed together in the MR.
- If implementation shows the spec is wrong or incomplete: fix the spec first (escalation rule applies), then the code. Canonical specs are updated in the same change.

## Maintainable architecture

- Optimize for long-term maintainability: keep modules cohesive, responsibilities clear, interfaces narrow, and coupling low.
- Make dependencies explicit. Inject side-effecting services at system boundaries rather than hard-coding them or locating them through shared global state.
- Prefer pure functions for deterministic logic where practical; isolate I/O and mutable state behind explicit boundaries.
- Prefer composition over inheritance. Use inheritance when substitutability and shared behavior are genuine, not just to reuse implementation.
- Avoid shared mutable global state. Immutable constants are fine; runtime state should have an explicit owner and lifecycle.

### Change matrix

| Change type | Spec artifact | Validation | Flag |
|---|---|---|---|
| New feature | Delta spec (ADDED) | User approval before code (peer review if high-impact) | Required if user-visible, or written justification |
| Behavior change | Delta spec (MODIFIED / REMOVED) | User approval before code (peer review if high-impact) | Required if user-visible |
| Customer-facing prompt, tool-docstring, or runtime agent-instruction change | Delta spec (MODIFIED / REMOVED) | User approval before change (peer review if high-impact) | Required; gate the user-visible behavior |
| Bugfix | Delta spec restating the violated (or missing) requirement; regression test | With the code | No |
| Refactor (no behavior change) | None: state "no behavior change"; existing tests pass unmodified | With the code | No |
| Docs / chore | None | With the code | No |

- Changes to LLM-facing text that can alter customer-visible behavior are behavior changes, not docs/chores, even when no executable code changes.
- A refactor that requires editing a test is a behavior change: reclassify it. A change spanning several rows is split, or the strictest row applies.
- **Brownfield**: if the touched area has no spec, draft a **baseline spec** of its current observable behavior (touched area only; mark doubtful points `OBSERVED (unconfirmed)`) **together with the delta spec in one pass**, and get both validated in a single review before implementing.

## Feature gating

- Applies to user-visible features and flagged behavior changes — not to refactors, bugfixes, docs, chores, internal developer tooling, or unexposed scaffolding.
- **Every user-visible new feature is gated by default**; releasing is a configuration change, not a deployment.
- The spec states either the flag (name, default state, rollout and cleanup expectations) **or** a written justification for having none. A missing decision is a spec gap.
- If a flag is required but undefined: **ask** for its name and semantics, record it in the spec, then proceed. Never invent a flag ad hoc.
- **Gate coverage is total**: the flag enables/disables *all* new development (code paths, changed behaviors, endpoints, runtime-effective schema/data changes, background jobs). Partial gating is a defect.
- Flag off ⇒ pre-existing behavior unchanged; flag on ⇒ the feature's properties hold. Both are tested.

## Tests (principles)

- Tests validate the spec. **Property-based testing (`hypothesis`) is the primary vehicle for domain logic, invariants, rules, and data transformations**; each such rule has at least one property test named `test_prop_req_<domain>_<number>_<rule>` (hyphens in `<domain>` become underscores, e.g. `REQ-USER-AUTH-001` → `test_prop_req_user_auth_001_<rule>`).
- Example-based, contract, or integration tests are used for plumbing, I/O boundaries, external service/LLM orchestration, exact-value fixtures, or illustrative cases where a property does not add value. They carry a one-line comment on or inside the test function: `# covers: REQ-X-NNN — <why>`.
- Never write vacuous property tests (e.g. `@given(st.just(...))`) merely to satisfy naming checks — either write a genuine property or use an example/integration test with `# covers:`.
- **Under-specified behavior is a spec defect, not a test problem**: fix the spec (escalation rule), do not absorb the gap in an example test.
- Coverage, traceability and mutation rules: see the skill.

## Test integrity

- **Never weaken, skip, loosen or delete a test to make an implementation pass.** The implementation bends, not the tests.
- A failing test has exactly three legitimate resolutions, in this order: (1) fix the implementation; (2) revise the spec, spec-first, landing spec + tests + code together; (3) fix a demonstrably defective test, quoting the spec passage that proves the defect.
- Weakening includes: narrowing a strategy or its bounds, deleting a pinned `@example`, asserting less, removing an error branch or relaxing an exception assertion, swallowing failures in conditionals/try-except, adding `skip`/`skipif`/`xfail`, lowering coverage, loosening a mock/fake.
- Flaky tests are fixed (deterministic boundaries, seeded strategies, injected clock/fakes), not deleted or perpetually skipped.
- Violations are review blockers, even under deadline pressure.

## Definition of Done (summary)

Spec reviewed and applied → tests pass → flag coverage total → coverage and traceability checks pass → mutation run on touched domain logic clean (or justified) → CI green → change archived. The exact checklist and the verification scripts are in the skill.
