# packages/agent-manifests/

> **Purpose:** Versioned agent manifest definitions
> **Status:** Reserved
> **Owner Phase:** Phase 6 (agent framework) and later
> **Planned Package Name:** `@sovereign/agent-manifests`
> **Runtime code allowed now:** No

---

## Purpose

This package will hold the versioned, declarative manifest definitions for all
Sovereign AI Studio specialist agents.

## Planned Contents

Agent manifests define:
- Agent ID and display name
- Domain and version
- Supported intents
- Required and optional tools
- Default and fallback model profiles
- Memory policy
- Knowledge policy
- Approval policy
- Risk level
- Output schemas
- Evaluation suite references
- Compatibility version

## Initial MVP Agents (Phase 11)

| Agent ID | Domain |
|---|---|
| `sovereign.assistant` | General assistance |
| `sovereign.coder` | Software development |
| `sovereign.writer` | Content creation |
| `sovereign.business` | Business documents |
| `sovereign.research` | Research and knowledge |
| `sovereign.market` | SEO and marketing |

## Current State

No agent manifests exist. Reserved boundary established in Phase 2 Step 7.

Do not create agent prompts, instruction files, or system prompts in this step.
Those belong to Phase 2 Step 9 (AI Agent Instruction Files).
