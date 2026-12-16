# Sovereign General Assistant (Phase 11, Step 64)

## Overview

`sovereign.general-assistant` is the first production specialist agent in Sovereign AI Studio.
It is **disabled by default** (`enabled_by_default: false`) and enabling it never grants blanket tool, provider, memory, or RAG permissions.

## Architecture

- **Database Migration**: `v0036_sovereign_general_assistant.py` (`LATEST_VERSION = 36`).
- **Manifest**: `services/sovereign-backend/src/sovereign_backend/agents/manifests/sovereign-general-assistant.json`.
- **Backend Package**: `services/sovereign-backend/src/sovereign_backend/agents/general_assistant/`.
- **API Routes**: `/api/v1/agents/general-assistant/*` (17 endpoints).
- **Electron IPC**: `GENERAL_ASSISTANT_IPC_CHANNELS` exposed under `window.sovereign.generalAssistant`.
- **Renderer UI**: `apps/desktop/src/renderer/agents/general-assistant-panel.tsx`.

## Safety & Policy Precedence

Prompt layers follow strict precedence:
1. `core_policy`
2. `permissions`
3. `agent_policy`
4. `skill_policy`
5. `project_security`
6. `user_prefs`
7. `session_instructions`
8. `retrieved_evidence`
9. `tool_output`
10. `untrusted_external`

High-risk domains (`medical`, `legal`, `financial`, `employment`, `government`, `cybersecurity`) trigger explicit boundary notices. Future specialists (Coding Agent, Writing & Publishing Agent, Business & Email Agent, Research Agent, SEO & Digital Marketing Agent) are recommended honestly as unavailable without impersonation.
