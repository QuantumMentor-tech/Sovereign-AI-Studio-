# Main Navigation and Workspace Layout

> **Status:** Phase 3 Step 14 — Complete

---

## Executive Summary

Step 14 adds the primary navigation shell to the Sovereign AI Studio desktop application. It provides a typed navigation registry, sidebar, workspace header, page header, breadcrumbs, content viewport, status bar, and skip link. All nine navigation destinations are defined; eight remain honest placeholders with future phase ownership.

## Layout Regions

```
AppShell
├── SkipLink
├── Sidebar (nav)
│   ├── ProductMark
│   ├── NavigationSections (scrollable)
│   └── CollapseControl
└── MainArea
    ├── WorkspaceHeader (header)
    ├── PageHeader
    │   ├── Breadcrumbs
    │   ├── h1 heading
    │   └── Page summary
    ├── ContentViewport (main #main-content)
    │   └── RouteContent
    └── StatusBar (footer)
```

## Navigation State

- In-memory React `useReducer` — no persistence, no router, no URL history
- Default route: `home`
- Default sidebar: expanded
- Session-only state — resets on reload

## Responsive Behavior

- Expanded: ≥1180px — full sidebar with labels
- Compact: 900–1179px — sidebar collapsible via user action
- Minimum: 900×600 — all navigation remains reachable

## Security Boundaries

- No new IPC channels
- Renderer does not import Electron or Node
- No storage APIs used
- Navigation logic lives entirely in the renderer

## Known Limitations

- No routing library
- No persistent navigation preferences
- No real workspace records
- Dashboard, settings, and feature destinations are placeholders
- Final visual identity deferred to Step 15
