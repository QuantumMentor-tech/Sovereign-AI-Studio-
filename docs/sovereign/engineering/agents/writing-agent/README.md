# Sovereign Writing and Publishing Agent (Phase 11, Step 66)

## Overview

`sovereign.writing-publishing-agent` is a source-aware, citation-aware, style-controlled, human-reviewed writing specialist.
It is **disabled by default** (`enabled_by_default: false`) and prepares local publication-ready files without publishing, posting, uploading, or sending.

## Architecture

- **Database Migration**: `v0038_sovereign_writing_publishing_agent.py` (`LATEST_VERSION = 38`).
- **Manifest**: `services/sovereign-backend/src/sovereign_backend/agents/manifests/sovereign-writing-publishing-agent.json`.
- **Backend Package**: `services/sovereign-backend/src/sovereign_backend/agents/writing_agent/`.
- **API Routes**: `/api/v1/agents/writing/*` (no publish endpoint).
- **Electron IPC**: `WRITING_AGENT_IPC_CHANNELS` exposed under `window.sovereign.writingAgent`.
- **Renderer UI**: `apps/desktop/src/renderer/agents/writing-studio-panel.tsx`.
