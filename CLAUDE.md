# Claude Coding Agent — Sovereign AI Studio Entry Point

> **Authority:** [`AGENTS.md`](AGENTS.md) is the authoritative repository instruction file.
> This file provides a concise entry point for Claude-based coding agents.
> It does not override, replace, or supersede `AGENTS.md`.

---

## Start Here

1. Read [`AGENTS.md`](AGENTS.md) — the universal repository instructions.
2. Read the current approved phase-and-step prompt provided by the project owner.
3. Read [`README.md`](README.md) and [`docs/sovereign/engineering/README.md`](docs/sovereign/engineering/README.md).
4. Read relevant engineering standards before any implementation work.
5. Inspect the repository state before making changes.

**Do not rely on chat-session memory as the source of truth for project state.
Repository documentation is authoritative. Evidence in the repository overrides assumptions.**

---

## Before Making Changes

- Confirm the current branch with `git rev-parse --abbrev-ref HEAD`.
- Run `python -m pytest --tb=no -q` and record the baseline test result.
- Read the target files and related tests before editing.
- Present a plan before making multi-file changes.

---

## Core Rules (Summary)

- Work only within the current approved step scope.
- Do not modify ForgeMind source (`main.py`, `src/`, `tests/`, `config/`).
- Do not add dependencies without approval.
- Do not push to a remote without explicit project-owner approval.
- Do not begin Phase 2 Step 10 or any later step.
- No secrets in code, logs, or commit messages.
- Run tests and inspect the complete diff before committing.

---

## Role-Specific Protocols

| Role | Protocol |
|---|---|
| Implementation | [`docs/sovereign/engineering/ai-agents/IMPLEMENTER_AGENT_PROTOCOL.md`](docs/sovereign/engineering/ai-agents/IMPLEMENTER_AGENT_PROTOCOL.md) |
| Independent review | [`docs/sovereign/engineering/ai-agents/INDEPENDENT_REVIEWER_PROTOCOL.md`](docs/sovereign/engineering/ai-agents/INDEPENDENT_REVIEWER_PROTOCOL.md) |
| Full operating manual | [`docs/sovereign/engineering/ai-agents/AI_AGENT_OPERATING_MANUAL.md`](docs/sovereign/engineering/ai-agents/AI_AGENT_OPERATING_MANUAL.md) |

---

## Tool Use

- Use tools only within the approved step scope.
- File writes, shell commands, and searches are permitted inside approved scope.
- Do not call external AI APIs, provider SDKs, or cloud services.
- Do not configure coding-agent platforms or CI/CD systems.

---

## Completion

Produce a completion report using:
[`docs/sovereign/engineering/ai-agents/COMPLETION_REPORT_TEMPLATE.md`](docs/sovereign/engineering/ai-agents/COMPLETION_REPORT_TEMPLATE.md)

Stop after completing the current step. Do not begin the next roadmap step.
