# Responsive Layout Contract

> **Status:** Phase 3 Step 14

---

## Layout Modes

### Expanded Desktop (≥1180px)

- Sidebar expanded (248px)
- Full navigation labels visible
- Full workspace header
- Full status bar text

### Compact Desktop (900–1179px)

- Sidebar collapsed via user action (72px icons only)
- Navigation accessible via icons + aria-label
- Workspace header may simplify
- Status bar reduces secondary text

### Below Minimum (< 900px)

The Electron window enforces `minWidth: 900`. If OS temporarily reports smaller:
- Content remains scrollable
- Navigation does not vanish
- No content becomes permanently unreachable

## Height Behavior (minimum 600px)

- Sidebar scrolls independently
- Main content scrolls
- Header remains visible
- Status bar remains stable

## Sidebar Collapse

- User-controlled toggle
- State: session-only (React state, no persistence)
- Animation respects `prefers-reduced-motion`
- Focus remains on toggle button after collapse/expand

## Overflow Rules

- No horizontal overflow at any supported width
- Navigation labels use `overflow: hidden; text-overflow: ellipsis`
- Content viewport: `overflow-y: auto; overflow-x: hidden`
- Status bar wraps or abbreviates — never scrolls the shell
