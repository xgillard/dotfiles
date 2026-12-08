---
name: code-review
description: >-
  Read-only review of a PR, diff, branch, or code snippet. Use when the user asks
  for a code review, feedback on changes, or a second opinion before merge.
---

# Code Review

Review `$ARGUMENTS` (default: the current change) **without modifying files**.
Follow the user's language and requested level of detail. Prefer a concise,
evidence-based review over an exhaustive list of speculative concerns.

## 1. Establish the review context

1. Read the applicable repository instructions and conventions that actually
   exist. Project-specific instructions take precedence for that repository;
   this portable skill does not replace them.
2. Understand the change's stated purpose from the PR, commit, linked issue,
   or user request. If expected behavior is ambiguous or conflicts with the
   spec, stop and ask in interactive mode rather than reviewing against a guess.
3. Read the complete change and enough surrounding code to trace affected
   callers, contracts, configuration, and error paths.

## 2. Review the change

Prioritize concrete regressions and violations of documented behavior:

- **Spec and intent**: Does the change meet its stated goal? For behavior
  changes, check the applicable OpenSpec delta and canonical spec for
  consistency. For bug fixes, check that the violated or missing requirement
  and regression are covered. Do not demand a spec for refactors or
  docs/chores where the harness change matrix does not require one.
- **Correctness and contracts**: Check boundary cases, state transitions,
  concurrency, compatibility, data/schema contracts, and error handling on
  changed paths.
- **Feature gating**: For gated features or behavior changes, verify the flag
  decision matches the spec and that all new behavior is gated. Flag-off
  behavior must remain unchanged.
- **Tests and test integrity**: Check that new or changed behavior has
  appropriate tests and that they cover the specified rules, invariants, and
  error branches. For domain logic, use the harness's property-test convention;
  for plumbing, I/O, integrations, and exact-value cases, check for a justified
  example/contract/integration test with `# covers: REQ-... — <why>`. Flag
  weakened assertions, narrowed strategies, deleted examples, or added skips
  that hide a failure.
- **Security and reliability**: Inspect relevant input validation,
  authorization, data exposure, resource bounds, and failure handling when
  changed code affects those surfaces. State evidence and impact; do not
  speculate beyond the diff and its reachable context.
- **Project conventions and maintainability**: Apply the repository's actual
  language and architecture rules. Assess whether changed modules remain
  cohesive with narrow responsibilities and whether dependencies are explicit
  and loosely coupled. Look for avoidable shared mutable global state and
  inheritance used where composition better fits. Treat top-level function
  count as no defect by itself; raise module organization only when it impairs
  cohesion, API clarity, or maintainability. Raise duplication, dead code, or
  complexity only when it creates a meaningful maintenance or correctness cost.

## 3. Validate

- Run the repository's relevant checks when feasible. If the harness
  `scripts/check.sh` is available, run it from the repository root; add
  `--docs` when the change affects documentation and the repo configures a
  docs build. For domain logic, run scoped mutation testing when practical, as
  described in the engineering skill.
- Do not modify code or tests to make checks pass. Report what ran, failures,
  and anything not run with the reason. Call a failure pre-existing only when
  there is evidence to establish that.

## 4. Report findings

List actionable findings first, ordered by severity. Each finding must:

- cite the changed file and precise line;
- explain the concrete failure mode or impact;
- suggest a focused fix or ask a specific question.

Use these levels:

- **Blocker**: likely correctness, security, or contract defect that should
  prevent merging.
- **Concern**: meaningful risk or harness/spec violation that should be
  addressed or explicitly resolved.
- **Nit**: optional, non-blocking improvement. Do not report formatter/linter
  output as a review nit.

Separate confirmed defects from judgment calls. Avoid praise, speculative
issues, and findings that merely restate a tool's output. If there are no
findings, say so plainly and include the validation status.

## 5. Output

```markdown
## Review: <short description>

**Verdict**: APPROVE | APPROVE WITH CHANGES | REQUEST CHANGES

### Findings
- **<Blocker | Concern | Nit>** — `path/to/file.py:42`: <finding, impact, and
  suggested fix or question>.

### Validation
- <Checks run and their result; checks not run and why>.

### Summary
<Briefly state whether the change meets its intent and any material remaining
risk.>
```

For a trivial documentation, comment, or formatting-only change, use a
one-paragraph review with the verdict and validation status; omit empty
sections. When the user targets a specific platform, adapt finding format to
that platform without changing the evidence or severity.
