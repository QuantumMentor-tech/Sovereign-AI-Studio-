# Navigation Information Architecture

> **Status:** Phase 3 Step 14

---

## Navigation Principles

1. The navigation registry is the single source of truth for all route metadata.
2. Route IDs are stable typed string literals — never generated at runtime.
3. Every destination has an honest availability state.
4. Placeholder destinations identify their future phase and step ownership.
5. No fake data, fake counts, or fake feature status is displayed.

## Route Registry

| Route ID | Label | Group | Step 14 Status | Future Owner |
|---|---|---|---|---|
| home | Home | primary | Available (structural) | Step 14 |
| workspaces | Workspaces | primary | Placeholder | Phase 3, Step 17 |
| agents | Agents | primary | Placeholder | Phase 6, Step 37 |
| models | Models | primary | Placeholder | Phase 5, Step 30 |
| knowledge | Knowledge | primary | Placeholder | Phase 8, Step 50 |
| tools | Tools | primary | Placeholder | Phase 7, Step 44 |
| model-lab | Model Lab | development | Placeholder | Phase 15, Step 93 |
| activity | Activity | development | Placeholder | Phase 4, Step 22 |
| settings | Settings | system | Placeholder | Phase 3, Step 17 |

## Default Route

`home` — structural foundation page.

## Placeholder Policy

Placeholder pages display:
- Destination name and description
- "Not yet implemented" status badge
- Future phase and step ownership
- No fake functionality, loading spinners, or dead buttons

## Keyboard Model

Standard Tab navigation. All navigation items are `<button>` elements with `role="menuitem"`. Active item has `aria-current="page"`. Collapsed items have `aria-label` for screen-reader access.
