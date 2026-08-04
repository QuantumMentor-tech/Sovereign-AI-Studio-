# Navigation Accessibility Baseline

> **Status:** Phase 3 Step 14

---

## Semantic Structure

| Region | HTML Element | ARIA Role | Label |
|---|---|---|---|
| Skip link | `<a href="#main-content">` | link | Skip to main content |
| Primary navigation | `<nav>` | navigation | Primary navigation |
| Navigation group | `<section>` | region | Group name |
| Navigation items | `<ul>` | menu | Group name |
| Navigation item | `<button>` | menuitem | Route label |
| Workspace header | `<header>` | banner | — |
| Main content | `<main id="main-content">` | main | — |
| Status bar | `<footer>` | contentinfo | Application status |

## Keyboard Navigation

- **Tab**: reaches all interactive elements in document order
- **Enter / Space**: activates navigation buttons
- **Skip link**: appears on focus, moves focus to `#main-content`

## Focus Order

1. Skip link
2. Sidebar navigation items (Home → Settings)
3. Sidebar collapse/expand control
4. Workspace header controls (if any)
5. Page content

## Active Route Announcement

- `aria-current="page"` on the active sidebar item
- Document title updated: `<Page> | Sovereign AI Studio`
- Page `<h1>` provides visible page identity

## Collapsed Sidebar Labels

All collapsed navigation buttons have `aria-label` and `title` set to the route's short label. Screen readers announce the destination name even when visual labels are hidden.

## Color Independence

- Active item uses `aria-current="page"` (not only color)
- Active left-border indicator supplements color
- Status bar uses text labels + colored dot (not only color)

## Reduced Motion

- Sidebar width transition: `transition: none` when `prefers-reduced-motion: reduce`
- Token `--motion-*` variables reset to `0ms`

## Known Limitations

- Full WCAG 2.2 AA audit deferred to Phase 3 Step 18
- Screen reader testing not yet automated
- Color contrast audit deferred to Step 15 (final token values)
