# Session API and IPC Contract

**Phase 6, Step 35**

## 1. Authenticated Backend Endpoints (22 new endpoints)

- Prompt Templates (6): `GET/POST /api/v1/prompt-templates`, `GET/PATCH /api/v1/prompt-templates/{template_id}`, `POST .../archive`, `POST .../restore`
- Generation Presets (7): `GET/POST /api/v1/generation-presets`, `GET/PATCH /api/v1/generation-presets/{preset_id}`, `POST .../archive`, `POST .../restore`, `POST .../compatibility`
- Sessions (9): `GET/POST /api/v1/generation-sessions`, `GET/PATCH /api/v1/generation-sessions/{session_id}`, `POST .../archive`, `POST .../restore`, `GET .../messages`, `POST .../context-preview`, `POST .../generate`

## 2. Typed Electron IPC & Preload (22 channels)

`SessionIpcChannels` defines 22 strictly typed channels exposed through:

- `window.sovereign.promptTemplates.*` (6 methods)
- `window.sovereign.generationPresets.*` (7 methods)
- `window.sovereign.sessions.*` (9 methods)
