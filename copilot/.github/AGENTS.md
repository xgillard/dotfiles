# LumiAssist — Agent Guide

LumiAssist is the customer-facing conversational assistant of **Luminus** (one of Belgium's largest energy suppliers). Because customers interact with it directly, behavioral reliability, accuracy, and tone directly affect the brand — treat regressions, silent failures, and sloppy edge cases as high severity.

## Architecture & stack

- **Runtime**: AWS Lambda executing a Docker container that serves a **FastAPI** application.
- **Agent layer**: FastAPI exposes the main LumiAssist orchestrator agent, which delegates to specialized conversational sub-agents.
- **Framework**: LumiAssist and its sub-agents are built with **bee-havior**, Luminus's internal layer on top of the **OpenAI Agents SDK**.
- **Tooling**: Python managed with `uv`, OpenSpec for specs, Quarto (`docs/`) for as-built documentation, GitLab CI (`.gitlab/`), and `just` for project recipes (`docs-build`, `bump`).

## Product goals & agent responsibilities

LumiAssist should be a **reliable and pleasant-to-use AI assistant**. Keep the conversation as natural as possible without sacrificing predictable behavior:

- Put deterministic business rules, decisions, state transitions, and execution flow in application code and workflows—not solely in the agent prompt. These behaviors must be testable and consistent.
- The LLM's role is to communicate naturally with the user, interpret requests, and route them to the appropriate workflows or sub-agents. Workflows own the deterministic reasoning and guide execution.
- Use conversation and application state to avoid asking for information the user has already provided. Ask only when required information is genuinely missing or ambiguous; do not make the user repeat themselves.
- Use prompts to shape tone and conversational behavior, not as the only enforcement mechanism for business rules or workflow state.

## How we work

Read the authoritative standards before changing code, specs, or tests (if you cannot load them due to context limits, say so rather than guessing):

- `engineering.instructions.md` — always applied: spec-driven workflow, escalation (interactive vs. autonomous), feature gating, test integrity.
- `python.instructions.md` — Python rules (`**/*.py`): typing-first, Pydantic at boundaries (incl. LLM tool I/O), `pydantic-settings`, Protocol-based DI, Polars, Google-style docstrings, `ruff` / `ty` / `pytest`.
- **Skill `.agents/skills/engineering/`** — load for **every** code, spec, or test change (Before / During / After checklist, coverage & mutation standards, verification scripts).

Drift rule: if this file, an instruction file, or the skill disagree, fix the conflict in the same merge request — never pick a side silently.

---

## Environment setup

Project tools are declared in the dev dependency group of `pyproject.toml`; **never install them individually or globally**.

```bash
# uv (once per machine, only if `uv --version` fails)
curl -LsSf https://astral.sh/uv/install.sh | sh
# project dependencies and dev tools (ruff, ty, pytest, pytest-cov, hypothesis, mutmut, diff-cover, commitizen, ...)
uv sync
# OpenSpec CLI (requires Node >= 20.19)
npm install -g @fission-ai/openspec@latest
```

- Check the core Python tools with `.agents/skills/engineering/scripts/doctor.sh` (fails on a missing tool).
- Repo tools for docs and versioning: `just` (`just --version`) and `quarto` (`quarto --version`, required for `just docs-build`).
- If a tool is missing, run the step above; ask before installing anything not listed here.

---

## Verification

Run verification scripts from the repository root:

| Purpose | Command |
|---|---|
| **Full gate (run before finishing)** | `.agents/skills/engineering/scripts/check.sh` |
| Full gate + docs build | `DOCS_BUILD_CMD="just docs-build" .agents/skills/engineering/scripts/check.sh --docs` |
| Spec traceability only | `.agents/skills/engineering/scripts/trace.sh` |
| Mutation (touched domain functions only) | `.agents/skills/engineering/scripts/mutate.sh <package>.<module>.<function>` |
| Tool versions | `.agents/skills/engineering/scripts/doctor.sh` |
| Single steps | `uv run ruff format` · `uv run ruff check` · `uv run ty check` · `uv run pytest` · `uv run pytest --cov --cov-branch` |
| Docs build | `just docs-build` |

`check.sh` = format check → lint → ty → pytest with branch coverage → diff coverage → traceability (→ docs build with `DOCS_BUILD_CMD="just docs-build"` and `--docs`). Mutation is run separately on the touched domain logic.

### Before you finish

1. Walk through the **After** section of the skill checklist.
2. `check.sh` passes with no failed step.
3. Mutation run done on touched domain logic; surviving mutants fixed or justified.
4. Docs updated in the same change (next section).
5. Final report: what changed, assumptions made ("Assumptions to validate"), `TODO(why)` items, surviving mutants, anything not done or not run.

---

## As-built documentation (`docs/`)

`docs/` is the as-built source of truth: a Quarto website published to GitLab Pages (https://lumiassist-fa9-6ef9c4.gitlab.io/) by the manual `publish-docs-site` job (`.gitlab/jobs/15-publish-docs.yml`): on `main` it publishes the site, on other branches a preview under `https://lumiassist-fa9-6ef9c4.gitlab.io/<branch-slug>/`. **Updating it is part of the change**, in the same merge request.

- Update docs when you change behaviour they describe:
  - add/remove/rename a tool or sub-agent → `docs/tools/` (regenerate catalogues with `.agents/skills/update-as-built-docs/scripts/`) and `docs/applications/control-tower.qmd`;
  - architecture, request flow, infrastructure → `docs/architecture.qmd`;
  - authentication, authorization, data handling → `docs/security.qmd`;
  - build, CI/CD, deployment → `docs/build/`.
- Larger sync: follow the `update-as-built-docs` skill (`.agents/skills/update-as-built-docs/SKILL.md`).
- Never invent rationale: interactive → ask for the "why"; autonomous → write `TODO(why): <question>` in the page and list it in the final report.
- Pages are `.qmd` with a `title` in front matter (no top-level `#`). Register new pages in the navbar in `docs/_quarto.yml`.
- Link other pages with relative `.qmd` links; link code outside `docs/` with a GitLab URL (`https://gitlab.com/luminusbe/luminusbe-neo/retail-ai/lumiassist_fa9/-/blob/main/<path>`), since relative links leaving `docs/` break on Pages.
- The API reference is generated from docstrings by quartodoc; list new modules under `quartodoc.sections` in `docs/_quarto.yml`.
- Verify the site builds before pushing: `just docs-build`.

---

## Boundaries

Local file edits and running local verification scripts/tests are allowed without asking.

### Ask before

Interactive mode: stop and ask. Autonomous mode: do not do it; mention it in the final report.

- deleting files or code outside the scope of the task;
- schema or data migrations;
- modifying CI configuration (`.gitlab/`);
- adding a runtime dependency (`uv add <package>` without `--dev`);
- calling external services or networks not already used by the project;
- creating git commits (unless explicitly requested by the task **and** a valid Jira ticket is known);
- running `just bump` (versioning/tagging — it stashes uncommitted changes, fetches tags, commits, and tags);
- opening or updating a merge request, or pushing.

### Never

- commit, log or print secrets or credentials; hard-code environment-specific values;
- `git push --force`, or rewrite history that has been pushed;
- bypass git hooks (`--no-verify`), including `commit-msg`;
- edit `uv.lock` by hand (use `uv`);
- weaken, skip or delete a test to make an implementation pass (see Test integrity);
- silence a lint or type diagnostic globally (a targeted suppression needs the rule code and a one-line reason);
- invent rationale, requirements or feature flags that the spec does not state.

---

## Managing dependencies

- This project uses **uv**. Never edit `uv.lock` by hand.
- Runtime package: `uv add <package>` (ask first, see Boundaries).
- Dev tool: `uv add --dev <package>`, e.g. `uv add --dev ruff ty pytest pytest-cov hypothesis mutmut diff-cover commitizen`.

---

## Commit messages

- Only create git commits when requested/authorized by the task **and** a valid Jira ticket is known (see Boundaries).
- Every agent-created commit must match what `uv run cz commit` would produce. Agents cannot answer its prompts: build the equivalent message and commit non-interactively.
- Header: `<type>(<scope>): <JIRA-TICKET> -- <short imperative summary>`, type one of `fix, feat, docs, style, refactor, perf, test, build, ci`.
- **JIRA ticket**, first match wins: (1) given in the user's request; (2) inferred from the current branch name (`[A-Z]+-[0-9]+`); (3) otherwise **ask the user** — never invent or fall back to a hard-coded ticket. In autonomous mode with no ticket available, do **not** commit: leave changes in the working tree and note it in the final report. Never copy explanatory text from the Jira prompt into the subject.
- Summary: short, imperative, lowercase, no trailing period. Body/footer only when useful (blank-line separated). Mark breaking changes with the configured Conventional Commit syntax.
- Validate before committing: `uv run cz check --message "<commit message>"`. Never bypass the `commit-msg` hook.

---

## Versioning (required before opening or updating a merge request)

- Always ask before running `just bump` (see Boundaries).
- CI (`.gitlab/scripts/version_check.sh`) fails any MR whose `pyproject.toml` version is not strictly greater than the one on `main`. Bump once your changes are committed, before pushing:
  ```bash
  just bump          # rc mode (default): e.g. 0.15.2-rc.12 -> 0.15.2-rc.13
  ```
- `just bump` (rc) for regular feature/fix MRs; `just bump release` only for preparing a production release. Preview with `just bump --dry`. The recipe stashes uncommitted changes, fetches tags from `origin`, runs commitizen (commits the bump to `pyproject.toml`, `uv.lock` and `CHANGELOG.md`, creates a local tag), then restores the stash.
- If `main` moved since you branched, rebase/merge `main` first, then bump. If a bump commit already exists, undo it first (drop that commit and delete its local tag), then re-run `just bump`.
- Do not push unless the user asks you to.
