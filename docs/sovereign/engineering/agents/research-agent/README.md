# Sovereign Research Agent (Phase 11, Step 68)

## Overview

`sovereign.research-agent` is an evidence-first research specialist for planning, discovering, evaluating, comparing, synthesizing, citing, and exporting local and approved public information.
It is **disabled by default** (`enabled_by_default: false`), with `allow_browser_research: false` by default.

## Architecture

- **Database Migration**: `v0040_sovereign_research_agent.py` (`LATEST_VERSION = 40`).
- **Manifest**: `services/sovereign-backend/src/sovereign_backend/agents/manifests/sovereign-research-agent.json`.
- **Backend Package**: `services/sovereign-backend/src/sovereign_backend/agents/research_agent/`.
- **API Routes**: `/api/v1/agents/research/*` (no arbitrary URL browsing endpoint).
- **Electron IPC**: `RESEARCH_AGENT_IPC_CHANNELS` exposed under `window.sovereign.researchAgent`.
- **Renderer UI**: `apps/desktop/src/renderer/agents/research-workspace-panel.tsx`.
