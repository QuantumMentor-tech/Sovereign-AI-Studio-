# Sovereign Business and Email Agent (Phase 11, Step 67)

## Overview

`sovereign.business-email-agent` is a local-first, draft-only specialist for professional email, replies, forwards, follow-ups, meetings, action items, and business documents.
It is **disabled by default** (`enabled_by_default: false`) and never connects to a mailbox, sends email, schedules calendars, reads contacts, executes payments, or signs contracts.

## Architecture

- **Database Migration**: `v0039_sovereign_business_email_agent.py` (`LATEST_VERSION = 39`).
- **Manifest**: `services/sovereign-backend/src/sovereign_backend/agents/manifests/sovereign-business-email-agent.json`.
- **Backend Package**: `services/sovereign-backend/src/sovereign_backend/agents/business_agent/`.
- **API Routes**: `/api/v1/agents/business/*` (no send endpoint).
- **Electron IPC**: `BUSINESS_AGENT_IPC_CHANNELS` exposed under `window.sovereign.businessAgent`.
- **Renderer UI**: `apps/desktop/src/renderer/agents/business-workspace-panel.tsx`.
