# Gemini Coding Agent — Sovereign AI Studio Entry Point

> **Authority:** [`AGENTS.md`](AGENTS.md) is the authoritative repository instruction file.
> This file provides a concise entry point for Gemini-based coding agents.
> It does not override, replace, or supersede `AGENTS.md`.

---

## Start Here

1. Read [`AGENTS.md`](AGENTS.md) — the universal repository instructions.
2. Read the current approved phase-and-step prompt provided by the project owner.
3. Read [`README.md`](README.md) and [`docs/sovereign/engineering/README.md`](docs/sovereign/engineering/README.md).
4. Read relevant engineering standards before any implementation work.

---

## Architecture and Design Review

Before implementing or modifying any code:

- Review the architecture documents under [`docs/sovereign/architecture/`](docs/sovereign/architecture/).
- Confirm the change respects process boundaries, dependency direction, and adapter isolation.
- Check design-system documentation for UI work.

---

## Frontend and UI Work

For any UI or frontend changes (Phase 3 and later):

- Run visual and responsive checks before and after changes.
- Do not redesign the UI without explicit project-owner approval.
- Capture before-and-after screenshots at standard viewport sizes.
- Verify dark theme completeness — dark mode is the primary theme.
- Check keyboard navigation and focus indicator visibility.
- WCAG 2.2 AA is the accessibility target.
- Test all mandatory interaction states.

Reference: [`docs/sovereign/engineering/UI_UX_IMPLEMENTATION_STANDARDS.md`](docs/sovereign/engineering/UI_UX_IMPLEMENTATION_STANDARDS.md)

---

## Core Rules (Summary)

- Work only within the current approved step scope.
- Do not modify ForgeMind source (`main.py`, `src/`, `tests/`, `config/`).
- Do not add dependencies without approval.
- Do not push to a remote without explicit project-owner approval.
- Do not begin Phase 2 Step 10 or any later step.
- Generated code must follow existing repository patterns and approved contracts.
- No secrets in code, logs, or commit messages.
- Run tests and inspect the complete diff before committing.

---

## Role-Specific Protocols

| Role | Protocol |
|---|---|
| Implementation | [`docs/sovereign/engineering/ai-agents/IMPLEMENTER_AGENT_PROTOCOL.md`](docs/sovereign/engineering/ai-agents/IMPLEMENTER_AGENT_PROTOCOL.md) |
| UI/UX review | [`docs/sovereign/engineering/ai-agents/UI_UX_REVIEW_AGENT_PROTOCOL.md`](docs/sovereign/engineering/ai-agents/UI_UX_REVIEW_AGENT_PROTOCOL.md) |
| Full operating manual | [`docs/sovereign/engineering/ai-agents/AI_AGENT_OPERATING_MANUAL.md`](docs/sovereign/engineering/ai-agents/AI_AGENT_OPERATING_MANUAL.md) |

---

## Completion

Produce a completion report using:
[`docs/sovereign/engineering/ai-agents/COMPLETION_REPORT_TEMPLATE.md`](docs/sovereign/engineering/ai-agents/COMPLETION_REPORT_TEMPLATE.md)

Stop after completing the current step. Do not begin the next roadmap step.
