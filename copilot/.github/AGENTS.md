# Agents Guidelines — LumiAssist

This file is the entry point for any coding agent working in this repository. It lists the standards that apply and owns the repo workflow rules (docs, tests, dependencies, commits, versioning) that exist nowhere else.

## Standards — read the source files, not copies

All engineering and Python standards live in dedicated instruction files, applied automatically by the harness. This file does **not** duplicate them; when in doubt, the instruction file is authoritative.

- [`engineering.instructions.md`](engineering.instructions.md) — applies to everything (`applyTo: **/*`). Spec-driven development: spec completeness and peer review, feature gating (every feature behind a flag, total gate coverage), property-based testing with `hypothesis`, **test integrity** (never weaken or delete a test to make an implementation pass), mutation testing with `mutmut`, branch coverage targets, and the Definition of Done.
- [`python.instructions.md`](python.instructions.md) — applies to all Python files (`applyTo: **/*.py`). Typing-first style, Pydantic validation at the boundaries (incl. LLM tool input/output models), pydantic-settings configuration, Protocol-based dependency injection, Polars preference, Google-style docstrings, and tooling (ruff, mypy, pytest).
- [`validation.instructions.md`](validation.instructions.md) — validation practices; largely superseded by `engineering.instructions.md`, kept for traceability.

Before writing or reviewing code, an agent must have read the relevant instruction file. If an agent cannot read them (e.g. context limits), it must say so rather than rely on memory.

Drift rule: if this file and an instruction file ever disagree, that is a defect — fix one of them in the same merge request. Never resolve the conflict by picking a side silently.

---

## Testing

- Use **pytest** for all tests; property tests with `hypothesis` per `engineering.instructions.md`.
- Run tests with a single command:
  ```bash
  uv run pytest
  ```
- Testing standards (traceability, coverage, integrity, mutation) are defined in `engineering.instructions.md` and are not restated here.

---

## As-built documentation (`docs/`)

The documentation in `docs/` is the as-built source of truth. It is a Quarto website, published to GitLab
Pages (https://lumiassist-fa9-6ef9c4.gitlab.io/) by the manual `publish-docs-site` job (`.gitlab/jobs/15-publish-docs.yml`): run on `main` it publishes the
site, run on any other branch it publishes a preview under `https://lumiassist-fa9-6ef9c4.gitlab.io/<branch-slug>/`. **Updating it is part of
the change, not a follow-up:** include the documentation update in the same merge request as the code.

- Update the docs whenever you change behaviour they describe, in particular:
  - adding, removing or renaming a tool or sub-agent → `docs/tools/` (regenerate the catalogues with the
    scripts in `.agents/skills/update-as-built-docs/scripts/`) and `docs/applications/control-tower.qmd`;
  - architecture, request flow or infrastructure → `docs/architecture.qmd`;
  - authentication, authorization or data handling → `docs/security.qmd`;
  - build, CI/CD or deployment → `docs/build/`.
- For a larger sync, follow the `update-as-built-docs` skill (`.agents/skills/update-as-built-docs/SKILL.md`).
  Do not invent rationale: ask for the "why" behind architectural and security decisions.
- Pages are `.qmd` files with a `title` in their front matter (no top-level `#` heading). Register new pages
  in the navbar in `docs/_quarto.yml`.
- Link to other pages with relative `.qmd` links. Link to code outside `docs/` with a GitLab URL
  (`https://gitlab.com/luminusbe/luminusbe-neo/retail-ai/lumiassist_fa9/-/blob/main/<path>`): relative links
  that leave `docs/` break on GitLab Pages.
- The API reference ("Technical Docs") is generated from docstrings by quartodoc; when you add a module that
  should appear in it, list it under `quartodoc.sections` in `docs/_quarto.yml`.
- Check that the site still builds before pushing: `just docs-build` (or run its two commands).

---

## Managing Dependencies

- This project uses **uv** as the package manager.
- Add runtime packages with `uv add <package>`.
- Add development tooling with the `--dev` flag, e.g. `uv add --dev ruff ty pytest`.

---

## Commit Messages

- Every agent-created commit must match the message produced by `uv run cz commit`.
  Since agents cannot answer its interactive prompts, construct the equivalent message
  and commit non-interactively; do not use a different commit-message format.
- Format the header as `<type>(<scope>): <JIRA-TICKET> -- <short imperative summary>`.
  Use one of the types offered by the configured
  prompt: `fix`, `feat`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, or `ci`.
- Before committing, ask the user for the JIRA ticket; default to `LUMI-12461` if not provided. Do not copy
  explanatory text from the Jira prompt into the commit subject.
- Keep the summary short, imperative, lowercase, and without a trailing period. Add a
  body or footer only when useful, using Conventional Commit blank-line separation.
  Mark breaking changes using the configured Conventional Commit syntax.
- Before committing, validate the complete message with
  `uv run cz check --message "<commit message>"`. Never bypass the `commit-msg` hook.

---

## Versioning (required before opening or updating a merge request)

- CI (`.gitlab/scripts/version_check.sh`) fails any MR whose `pyproject.toml` version is not strictly
  greater than the one on `main`. Bump the version once your changes are committed, before pushing the branch:
  ```bash
  just bump          # rc mode (default): e.g. 0.15.2-rc.12 -> 0.15.2-rc.13
  ```
- Use `just bump` (rc) for regular feature/fix MRs. `just bump release` is only for preparing a production release.
- Preview with `just bump --dry`. The recipe stashes uncommitted changes, fetches tags from `origin`, runs commitizen (which commits
  the bump to `pyproject.toml`, `uv.lock` and `CHANGELOG.md` and creates a local tag), then restores the stash.
- If `main` moved since you branched, rebase/merge `main` first, then bump, so the new version is above `main`'s.
