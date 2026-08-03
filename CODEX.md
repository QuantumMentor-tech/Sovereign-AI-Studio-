# Codex Coding Agent — Sovereign AI Studio Entry Point

> **Authority:** [`AGENTS.md`](AGENTS.md) is the authoritative repository instruction file.
> This file provides a concise entry point for OpenAI Codex-based coding agents.
> It does not override, replace, or supersede `AGENTS.md`.

---

## Start Here

1. Read [`AGENTS.md`](AGENTS.md) — the universal repository instructions.
2. Read the current approved phase-and-step prompt provided by the project owner.
3. Read [`README.md`](README.md) and [`docs/sovereign/engineering/README.md`](docs/sovereign/engineering/README.md).
4. Read relevant engineering standards before any implementation work.

---

## Branch and Worktree Isolation

- Work on a dedicated branch or worktree per step.
- Branch naming: `phase-<N>/step-<N>-<description>`
- Confirm the correct branch before any file modification.
- Multiple agents must not edit the same branch simultaneously.

---

## Baseline Tests

- Run `python -m pytest --tb=no -q` before making any changes.
- Record all results: collected, passed, failed, skipped.
- Record every pre-existing failure by name.
- Run tests again after changes and compare.
- An unexplained regression blocks the commit.

---

## Diff Inspection

- Inspect each file diff before staging: `git diff <file>`
- Inspect the complete staged diff before committing: `git diff --cached`
- Do not perform broad repository rewrites.
- Do not modify files outside the approved step scope.

---

## Core Rules (Summary)

- Comply with the current step boundary — no next-step work.
- Do not add or upgrade dependencies without explicit approval.
- Do not push to a remote without explicit project-owner approval.
- Do not automatically implement the next roadmap step.
- Do not modify ForgeMind source (`main.py`, `src/`, `tests/`, `config/`).
- No secrets in code, logs, or commit messages.

---

## Reviewer Mode

When operating as a reviewer:

- Begin in read-only mode.
- Do not edit files during the initial review pass.
- Produce findings first, organized by severity.
- Only make fixes after the project owner explicitly requests implementation of the reviewed findings.

---

## Role-Specific Protocols

| Role | Protocol |
|---|---|
| Implementation | [`docs/sovereign/engineering/ai-agents/IMPLEMENTER_AGENT_PROTOCOL.md`](docs/sovereign/engineering/ai-agents/IMPLEMENTER_AGENT_PROTOCOL.md) |
| Independent review | [`docs/sovereign/engineering/ai-agents/INDEPENDENT_REVIEWER_PROTOCOL.md`](docs/sovereign/engineering/ai-agents/INDEPENDENT_REVIEWER_PROTOCOL.md) |
| Full operating manual | [`docs/sovereign/engineering/ai-agents/AI_AGENT_OPERATING_MANUAL.md`](docs/sovereign/engineering/ai-agents/AI_AGENT_OPERATING_MANUAL.md) |

---

## Completion

Produce a completion report using:
[`docs/sovereign/engineering/ai-agents/COMPLETION_REPORT_TEMPLATE.md`](docs/sovereign/engineering/ai-agents/COMPLETION_REPORT_TEMPLATE.md)

Stop after completing the current step. Do not begin the next roadmap step.
