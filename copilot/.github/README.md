# Python Agentic Coding Harness

Portable engineering harness for Python repositories using spec-driven development (OpenSpec), property-based testing (Hypothesis), static checks (`ruff`, `ty`), diff coverage (`diff-cover`), and scoped mutation testing (`mutmut`).

## Structure & portability

| Path | Scope | Purpose |
|---|---|---|
| `instructions/engineering.instructions.md` | **Portable** | Always-on engineering rules (spec-first, escalation, feature gating, test integrity). |
| `instructions/python.instructions.md` | **Portable** | Python standards (`**/*.py`: typing, Pydantic boundaries, LLM tools, DI, logging, docstrings). |
| `skills/engineering/` | **Portable** | Skill entry point (`SKILL.md`), Before / During / After checklist (`CHECKLIST.md`), detailed standards (`references/standards.md`), and verification scripts (`scripts/`). |
| `AGENTS.md` | **Repo-specific** | Example configured for **LumiAssist** (product context, stack, docs, CI, Jira, versioning). Replace/adapt per target repository. |

Everything under `instructions/` and `skills/` is repository-agnostic. Keep project-specific conventions (docs site, CI, ticketing, release tooling) exclusively in the target repository's `AGENTS.md`.

## Installing into a repository

Copy `AGENTS.md` to the repository root (adapted to that repo), and place the portable files where your coding agent discovers them:

- **GitHub Copilot**
  - `instructions/engineering.instructions.md` → `.github/instructions/engineering.instructions.md`
  - `instructions/python.instructions.md` → `.github/instructions/python.instructions.md`
  - `skills/engineering/` → `.agents/skills/engineering/`
- **Claude Code**
  - `instructions/engineering.instructions.md` → `.claude/rules/engineering.md`
  - `instructions/python.instructions.md` → `.claude/rules/python.md`
  - `skills/engineering/` → `.claude/skills/engineering/` (or `.agents/skills/engineering/`)

All scripts under `skills/engineering/scripts/` are location-independent and run from the target repository root.
