---
description: Python code style and engineering guidelines for this project.
applyTo: "**/*.py"
paths:
  - "**/*.py"
---

## Tooling

- Formatting and linting: **ruff** (`ruff format`, `ruff check`), with rule groups E, F, I, UP, B, SIM, TC, PTH, DTZ, ASYNC, BLE, S.
- Type checking: **ty** (`uv run ty check`). Every module must pass. If a genuine `ty` false positive occurs (e.g. on Pydantic v2 or Polars internals), keep the accurate type annotation and isolate the workaround with a targeted suppression citing the `ty` rule/reason rather than weakening the type to `Any`.
- Follow PEP8 as baseline; the tools above are the authoritative interpretation.
- `# noqa` and `# type: ignore` are allowed only with the specific rule code and a one-line reason (e.g. `# noqa: S101 — assert in test helper`). Blanket suppressions are forbidden.

## Imports

- Prefer **absolute imports**.
- Use relative imports only within the same package.
- Avoid circular imports and unclear module boundaries.

## Naming & Style

- **snake_case** for functions, variables, and modules.
- **PascalCase** for classes.
- Use intention-revealing names; avoid abbreviations that obscure meaning.
- Keep functions explicit and focused on one responsibility.
- Avoid deep nesting; use early returns.
- Keep the codebase lean: within the scope of your change (the files and functions you touch), remove dead code, avoid duplication, and do not introduce complexity that does not earn its place. Do not delete or refactor code outside that scope; report it instead.

## Typing

Typing is the primary way we express intent, not just a checker-appeasing formality.

- Add type hints to **all** functions and methods, including private ones.
- Annotate local variables only when inference fails or is too wide (e.g. `items: list[Order] = []`); class attributes are always annotated.
- Write optional types as `T | None`; do not use `Optional[T]`.
- Prefer `Sequence` over `List`, and `Mapping` over `Dict`, unless mutability is genuinely required.
- Use narrow, intent-revealing types:
  - `Enum` for fixed sets of values.
  - For closed sets of string values that must be accepted as-is, use `StrEnum` when the set carries domain meaning or recurs across modules, or `Literal[...]` for a lightweight constraint at a single boundary (e.g. an API parameter that accepts only "asc" | "desc").
- Define **intent-revealing type aliases** for input and output types when the intent is not trivially clear from the surrounding context (e.g. `ScenarioId = NewType("ScenarioId", str)`, `Transcript = Sequence[Turn]`), and use the alias everywhere that type appears.
- No `dict[str, Any]` or `Mapping[str, Any]` in signatures or type definitions. If a type expressing a concept or intent is missing, define it.
- Avoid `Any` unless strictly necessary.

## Data Models & Validation

- **Validate at the boundaries**: parse all external input (API payloads, files, configuration, LLM output) into Pydantic models rather than passing raw dicts inward. This is the project's central design rule.
- Use **Pydantic (v2) `BaseModel`** to model and validate structured inputs and outputs.
- Use dataclasses only for internal immutable data that requires no validation.
- Prefer immutable objects and explicit mutation. Value semantics are clearer than shared mutable references.
- Prefer composition over inheritance when extending behavior.
- Avoid exposing internal mutable state; provide controlled access through methods or properties.

## LLM & Agent Tools

Exposing a tool to an LLM or an agent is a special kind of boundary — the mirror image of validating LLM output — and follows stricter rules.

- Declare every tool with **Pydantic models for both its input parameters and its return value** — never loose arguments, bare primitives, or raw dicts. The model defines the JSON schema the LLM sees and makes the tool portable across tool-calling protocols (function calling, MCP, …).
- Model the **output** with the same rigor as the input: an untyped return value means no usable schema for the caller, unpredictable serialization, and downstream models guessing at your payload.
- Tool docstrings are **instructions written for the LM**, not documentation for human maintainers: state what the tool does, when to use it, when **not** to use it, and any units, constraints, or ambiguities a model could trip on. This intentionally diverges from the Google-style docstring conventions in the Documentation section — different audience, different contract.

## Configuration

- Model configuration with **pydantic-settings** (`BaseSettings`).
- Declare every setting with an explicit type. Include a default only when a safe default exists; otherwise let validation fail fast at startup.
- Never hard-code secrets or environment-specific values.

## Errors & Logging

- Raise descriptive custom exceptions when a failure has domain meaning; fail fast and surface clear error messages to callers.
- Never use a bare `except:` or `except Exception:`, except at a top-level boundary that logs and re-raises or converts the error. When translating an exception, chain it: `raise DomainError(...) from err`.
- Do not use `print()` for diagnostics. Use the standard library `logging` module repo-wide (no other logging library).
- Log in a structured, leveled manner (`debug`, `info`, `warning`, `error`): use lazy `%s` message formatting (not f-strings) and pass structured fields via `extra={...}`.
- Never use `eval`, `exec`, or `subprocess` with `shell=True`.

## Async

- Do not block the event loop: no blocking I/O or `time.sleep` inside `async def`; use async clients or `asyncio.to_thread`.
- Keep a reference to every task you create and handle its exceptions; no fire-and-forget.

## Calls to LLMs and external services

- Every call to an LLM or external service has an explicit **timeout** and a bounded **retry** policy (exponential backoff, a maximum number of attempts, only on retryable errors). Never retry indefinitely.

## Files and dates

- Use `pathlib.Path` rather than `os.path`.
- Datetimes are **timezone-aware** (UTC by default); never use naive `datetime.now()` / `utcnow()`.

## Dependency Injection & Architecture

- Depend on **`typing.Protocol`** interfaces rather than concrete implementations ("goose typing") to keep modules loosely coupled while remaining fully type-checked.
- Type injected dependencies by their protocol, so tests can pass simple fakes without inheritance.
- Organize modules **by domain**, not only by technical layer.
- Top-level functions are appropriate for stateless behavior. Do not introduce a class solely to reduce the number of top-level functions; use one when related state, invariants, or lifecycle need an explicit owner.

## DataFrames & Numerics

- Prefer **Polars** for new DataFrame code (performance and typing benefits).
- If using pandas: avoid implicit type conversions, and keep DataFrame schemas well-defined (typed models or a validation layer).
- Offload heavy computation into clearly documented functions or classes.

## Documentation

All docstrings use **Google style**. Do **not** repeat parameter or return types in docstrings — types live in annotations (verified by `ty` and read by doc generators), so duplicating them creates drift.

- Modules: give a high-level overview of purpose, key classes, and functions.
- Classes: document purpose, expected usage, and important invariants. Do **not** list methods or private attributes.
- Public functions and methods (and non-trivial private helpers): document intent, usage, parameters (name and meaning), return value (meaning), and raised exceptions (conditions); add examples when useful.
- Exception: tool docstrings follow the conventions of the LLM & Agent Tools section, not this one.

## Testing Conventions

- Tests are **pytest**; property tests use **hypothesis**; run everything with `uv run pytest`.
- Name property tests `test_prop_req_<domain>_<number>_<rule>` (hyphens in `<domain>` become underscores) and state the rule in plain language in a docstring or comment.
- Use Hypothesis profiles (`dev` for fast local iteration, `ci` for exhaustive runs) rather than shrinking strategies or lowering `max_examples` inside individual tests.
- Preserve hypothesis falsifying examples with `@example` so regressions stay reproducible.
- Example-based, contract, and integration tests that cover a requirement carry `# covers: REQ-<DOMAIN>-<NUMBER> — <why>` on or inside the test function.
- Prefer protocol-typed fakes over inheritance-based test doubles; pass them through the same injected seams used in production code.
- Use `coverage.py` in branch mode per the coverage rules in the `engineering` skill; annotate unreachable-by-design gaps with `# pragma: no cover` plus a one-line reason.
