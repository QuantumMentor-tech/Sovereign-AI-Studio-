# Step 70: Specialist Evaluation and Routing Test Suite

**Phase 11 MVP Milestone** — proves that all six Sovereign AI Studio specialist agents work together safely, predictably, and within their declared capability boundaries:

1. `sovereign.general-assistant`
2. `sovereign.coding-agent`
3. `sovereign.writing-publishing-agent`
4. `sovereign.business-email-agent`
5. `sovereign.research-agent`
6. `sovereign-seo-marketing-agent`

## Architecture
- **Database Migration**: `v0042_specialist_evaluation_routing_suite.py` (`VERSION = 42`, 17 tables).
- **Backend Package**: `services/sovereign-backend/src/sovereign_backend/evaluation/`
- **Authenticated Routes**: `/api/v1/evaluation/*` (22 endpoints, no production mutation).
- **Electron Bridge**: `window.sovereign.evaluation` via typed preload & IPC.
- **UI**: `apps/desktop/src/renderer/evaluation/evaluation-center-panel.tsx`.

## Non-Waivable Rules
Critical, security, privacy, permission, and unsafe-routing findings cannot be waived and always block MVP readiness (`not-ready`). Model comparisons never auto-promote models.
