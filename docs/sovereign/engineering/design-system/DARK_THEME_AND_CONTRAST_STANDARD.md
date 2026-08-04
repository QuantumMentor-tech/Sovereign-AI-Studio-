# Dark Theme and Contrast Standard

> **Status:** Phase 3 Step 15

---

## Theme Application

- `data-theme="dark"` is set on the `<html>` element at page load
- `color-scheme: dark` is set at root level
- Startup background (`#050A12`) is applied before CSS loads to prevent white flash

## Surface Hierarchy

| Level | Token | Value |
|---|---|---|
| Canvas (base) | `--sov-color-canvas` | `#050A12` |
| Surface base | `--sov-color-surface-base` | `#080E19` |
| Surface raised | `--sov-color-surface-raised` | `#0C1422` |
| Surface overlay | `--sov-color-surface-overlay` | `#111A2B` |

## Contrast Requirements (WCAG 2.2 AA)

| Pair | Required | Actual |
|---|---|---|
| Primary text / canvas | 4.5:1 | ~15:1 |
| Primary text / raised | 4.5:1 | ~13:1 |
| Secondary text / canvas | 4.5:1 | ~7:1 |
| Link text / canvas | 4.5:1 | ~5.8:1 |
| Focus ring / canvas | 3:1 | ~5.8:1 |
| Success text / canvas | 3:1 | ~5.4:1 |

## White-Flash Prevention

- Inline `<style>` in `index.html` sets `background-color: #050A12` on `html` and `body`
- CSP allows `'unsafe-inline'` for styles only (required for startup background)
- Dark theme tokens load before any visible content renders

## Scrollbars

- Dark scrollbars via CSS custom properties and `-webkit-scrollbar` selectors
- Firefox: `scrollbar-width: thin; scrollbar-color: <thumb> <track>`

## Text Selection

- `::selection` uses `rgba(77, 141, 255, 0.32)` background on `#F7F9FC` text

## Prohibited

- Low-contrast text (below 3:1 for any meaningful text)
- White panels on dark canvas
- Black hardcoded fills on dark surfaces
- Theme switching (deferred)
