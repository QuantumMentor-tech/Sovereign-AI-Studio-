# Sovereign Coding Agent (Phase 11, Step 65)

## Overview

`sovereign.coding-agent` is a repository-aware, plan-first, diff-based, test-driven, permission-controlled software-development specialist.
It is **disabled by default** (`enabled_by_default: false`) and never executes raw shell, direct file writes, remote Git operations, or automatic commits.

## Architecture

- **Database Migration**: `v0037_sovereign_coding_agent.py` (`LATEST_VERSION = 37`).
- **Manifest**: `services/sovereign-backend/src/sovereign_backend/agents/manifests/sovereign-coding-agent.json`.
- **Backend Package**: `services/sovereign-backend/src/sovereign_backend/agents/coding_agent/`.
- **API Routes**: `/api/v1/agents/coding/*` (authenticated endpoints).
- **Electron IPC**: `CODING_AGENT_IPC_CHANNELS` exposed under `window.sovereign.codingAgent`.
- **Renderer UI**: `apps/desktop/src/renderer/agents/coding-agent-panel.tsx`.
