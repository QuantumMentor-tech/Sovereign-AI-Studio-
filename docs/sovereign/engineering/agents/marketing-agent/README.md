# Sovereign SEO and Digital Marketing Agent (Phase 11, Step 69)

## Overview

`sovereign-seo-marketing-agent` is an ethical, evidence-aware SEO and digital-marketing specialist for audits, strategy, content planning, campaign drafts, measurement plans, and local export.
It is **disabled by default** (`enabled_by_default: false`) and never publishes, sends, posts, spends, logs into accounts, or deploys tracking.

## Architecture

- **Database Migration**: `v0041_sovereign_seo_marketing_agent.py` (`LATEST_VERSION = 41`).
- **Manifest**: `services/sovereign-backend/src/sovereign_backend/agents/manifests/sovereign-seo-marketing-agent.json`.
- **Backend Package**: `services/sovereign-backend/src/sovereign_backend/agents/marketing_agent/`.
- **API Routes**: `/api/v1/agents/marketing/*` (no publish, send, account, tracking, or spending endpoints).
- **Electron IPC**: `MARKETING_AGENT_IPC_CHANNELS` exposed under `window.sovereign.marketingAgent`.
- **Renderer UI**: `apps/desktop/src/renderer/agents/marketing-workspace-panel.tsx`.
