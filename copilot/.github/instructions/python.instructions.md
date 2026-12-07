---
description: Python code style and engineering guidelines for this project.
applyTo: "**/*.py"
---

## Purpose

These guidelines define how Python code is written, structured, and reviewed in this project. They exist to make the codebase predictable: anyone opening a module should immediately see what is validated, where boundaries are, and what is pure logic. Rules marked with **must** are enforced in review and by tooling; **prefer** marks strong defaults that can be deviated from with justification.

## Tooling

- Formatting and linting: **ruff** (`ruff format`, `ruff check`), with rule groups E, F, I, UP, B, SIM, TCH.
- Type checking: **mypy** — strict mode wherever feasible. Every module must pass.
- Follow PEP8 as baseline; the tools above are the authoritative interpretation.

## Imports

- Prefer **absolute imports**.
- Use relative imports only within the same package.
- Avoid circular imports and unclear module boundaries.

## Naming & Style

- **snake_case** for functions, variables, and modules.
- **PascalCase** for classes.
- Use intention-revealing names; avoid abbreviations that obscure meaning.
- Keep functions short, explicit, and focused on one responsibility.
- Prefer pure functions (no hidden I/O or global state) wherever possible.
- Avoid deep nesting; use early returns.
- Keep the codebase lean: aggressively remove dead code, avoid duplication, and do not introduce complexity that does not earn its place.

## Typing

Typing is the primary way we express intent, not just a checker-appeasing formality.

- Add type hints to **all** functions and methods, including private ones.
- Do not annotate local variables unless they are class attributes.
- Pick one optional-type style and use it consistently: `Optional[T]` or `T | None`.
- Prefer `Sequence` over `List`, and `Mapping` over `Dict`, unless mutability is genuinely required.
- Use narrow, intent-revealing types:
  - `Enum` for fixed sets of values.
  - For closed sets of string values that must be accepted as-is, use `StrEnum` when the set carries domain meaning or recurs across modules, or `Literal[...]` for a lightweight constraint at a single boundary (e.g. an API parameter that accepts only "asc" | "desc").
- Define **intent-revealing type aliases** for input and output types when the intent is not trivially clear from the surrounding context (e.g. `ScenarioId = NewType("ScenarioId", str)`, `Transcript = Sequence[Turn]`), and use the alias everywhere that type appears.
- No `dict[str, Any]` in signatures or type definitions. If a type expressing a concept or intent is missing, define it.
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
- Do not use `print()` for diagnostics. Use one consistent logging approach repo-wide: **loguru** or stdlib `logging`.
- Log in a structured, leveled manner (`debug`, `info`, `warning`, `error`).

## Dependency Injection & Architecture

- Do not hard-code dependencies that perform I/O (network clients, file access). Inject them.
- Depend on **`typing.Protocol`** interfaces rather than concrete implementations ("goose typing") to keep modules loosely coupled while remaining fully type-checked.
- Type injected dependencies by their protocol, so tests can pass simple fakes without inheritance.
- Organize modules **by domain**, not only by technical layer.

## DataFrames & Numerics

- Prefer **Polars** for new DataFrame code (performance and typing benefits).
- If using pandas: avoid implicit type conversions, and keep DataFrame schemas well-defined (typed models or a validation layer).
- Offload heavy computation into clearly documented functions or classes.

## Documentation

All docstrings use **Google style**.

- Modules: give a high-level overview of purpose, key classes, and functions.
- Classes: document purpose, expected usage, and important invariants. Do **not** list methods or private attributes.
- Functions and methods (including private): document intent, usage, parameters, return values, and raised exceptions; add examples when useful. For each parameter, document its name, type, and meaning; for returns, the type and meaning; for exceptions, the conditions under which they are raised.
- Exception: tool docstrings follow the conventions of the LLM & Agent Tools section, not this one.

## Testing Conventions

Engineering-level testing standards (spec-driven properties, hypothesis, coverage, mutation testing, and the test-integrity rules — never weaken a test to make an implementation pass) are defined in `engineering.instructions.md` and apply here unchanged. This section covers only the Python-facing conventions.

- Tests are **pytest**; property tests use **hypothesis**; run everything with `uv run pytest`.
- Name property tests `prop_[requirement-id]_[rule]` and state the rule in plain language in a docstring or comment.
- Preserve hypothesis falsifying examples with `@example` so regressions stay reproducible.
- Example-based tests must justify their existence with a one-line comment explaining why a property was not suitable.
- Prefer protocol-typed fakes over inheritance-based test doubles; pass them through the same injected seams used in production code.
- Use `coverage.py` in branch mode for the 100%-on-spec-defined-behavior target; annotate justified gaps with `# pragma: no cover` plus a one-line reason.
