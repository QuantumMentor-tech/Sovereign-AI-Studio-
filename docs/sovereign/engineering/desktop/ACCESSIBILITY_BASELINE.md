# Accessibility Baseline — Sovereign AI Studio Desktop

## Purpose

This document records the accessibility baseline established in Phase 3 Step 18.
It describes what was tested, the methods used, known limitations, and future work.

## Scope

The accessibility baseline covers the Sovereign AI Studio Electron desktop application renderer.
It includes the application shell, sidebar navigation, Dashboard, onboarding dialog,
Settings interface, placeholder pages, reusable component library, and the route-change
announcement system.

## WCAG Target

**WCAG 2.2 AA** where applicable to a desktop-rendered web interface delivered through Electron.

## Certification Disclaimer

> Step 18 establishes a tested accessibility baseline. It is **not a legal certification**
> and is **not a substitute** for audits by users with disabilities and qualified
> accessibility professionals. Automated checks detect a subset of issues.
> Manual review and user testing with assistive technology are required for
> comprehensive accessibility evaluation.

## Landmarks

| Landmark | Element | Label | Status |
|---|---|---|---|
| Main | `<main>` / `role="main"` | — | Required, exactly one |
| Navigation | `<nav>` | "Primary navigation" | Present |
| Status bar | `<footer>` / `role="contentinfo"` | — | Present |
| Page header | `<header>` | — | Present |

## Headings

Every route produces a single page-level heading.
- Dashboard: `h2#dashboard-heading` — "Sovereign AI Studio"
- Settings: `h2#settings-heading` — "Settings"
- Placeholder pages: heading provided through EmptyState component
- Not-found page: heading provided through EmptyState component
- Heading hierarchy: page heading → section headings → card headings

## Accessible Names

- All navigation buttons carry `aria-label` when collapsed and visible text when expanded.
- All dialog titles use `aria-labelledby` pointing to the dialog heading.
- All form controls are associated with labels through `<label for>` or `aria-labelledby`.
- All icon buttons carry `aria-label`.

## Forms

| Control | Location | Label Method | Status |
|---|---|---|---|
| Density Select | Onboarding Interface step | `<label for>` via FormField | Pass |
| Motion Select | Onboarding Interface step | `<label for>` via FormField | Pass |
| Runtime Switch | Onboarding Interface step | `aria-label` | Pass |
| Density Select | Settings General | `<label for>` via FormField | Pass |
| Motion Select | Settings Accessibility | `<label for>` via FormField | Pass |
| Runtime Switch | Settings General | `aria-label` | Pass |

## Status Announcements

- Session preference reset: Announced through `AccessibilityLiveRegion` (polite, atomic).
- Route changes: Announced through `RouteAnnouncer` (polite, no focus move).
- Status badges: Include text label alongside color indicator.

## Route Announcements

The `RouteAnnouncer` component:
- Uses a polite live region (`aria-live="polite"`, `aria-atomic="true"`).
- Announces the visible page heading label plus "page" (e.g., "Dashboard page").
- Does not announce on initial load.
- Does not announce duplicate consecutive routes.
- Does not expose internal route IDs.
- Does not move visual focus.

## Dialogs

| Dialog | Label Method | Close | Escape | Focus |
|---|---|---|---|---|
| Onboarding | `aria-labelledby` (title) | Button + Escape | Yes | Restored to trigger on close |

## Tabs

| Interface | Tab Role | Panel Role | `aria-controls` | `aria-labelledby` |
|---|---|---|---|---|
| Settings | `role="tab"` | `role="tabpanel"` | Present | Present |

## Keyboard

Keyboard-only workflow verified:
- Skip link visible on focus and functional.
- Navigation sidebar reachable by Tab.
- All route buttons keyboard-operable (Enter/Space).
- Onboarding dialog openable, navigable, closable by keyboard.
- Settings tabs navigable by Arrow keys per Tabs component.
- All form controls operable by keyboard.
- Dialog restores focus on close.
- No keyboard traps detected.
- No positive tabindex in renderer source.

## Focus

- Focus ring visible on all interactive elements via `:focus-visible` rule.
- Focus ring uses `--sov-color-focus-ring` token (8.5:1 contrast on dark canvas).
- Focus ring preserved in forced-colors mode using `outline: 3px solid Highlight`.
- No global `outline: none` without replacement.
- Onboarding step changes move focus to step heading (`tabIndex={-1}`).
- Dialog close restores focus to trigger element via Dialog component.

## Contrast

- Dark theme provides minimum WCAG AA contrast for all text/background combinations.
- Primary text (#F7F9FC on #050A12) = ~18:1 ratio.
- Secondary text (#C2CBD9 on #0C1422) = ~8.5:1 ratio.
- Accent (#4D8DFF on #050A12) = ~5.2:1 ratio.
- Focus ring (#8AB8FF on #050A12) = ~8.5:1 ratio.
- Status badge text colors meet 4.5:1 minimum.

## Reduced Motion

- `@media (prefers-reduced-motion: reduce)` collapses all transitions to 0.01ms globally.
- Session preference "Reduced motion" sets `data-motion="reduced"` on document root.
- Sidebar collapse transition disabled in reduced motion.
- Spinner animation stops in reduced motion.
- Button/tab transitions disabled in reduced motion.

## Forced Colors

CSS `@media (forced-colors: active)` is present in:
- `actions.css`: Button and IconButton boundaries, focus treatment
- `forms.css`: TextInput, TextArea, Select, Checkbox, Switch boundaries
- `dialog.css`: Dialog boundary
- `tabs.css`: Tab selection state
- `surfaces.css`: Card, Badge, StatusBadge boundaries
- `feedback.css`: Alert intent indicators
- `global.css`: Global focus treatment, navigation active state, skip link
- `app-shell.css`: Navigation landmark boundary
- `navigation.css`: Active route treatment

## Text Spacing

WCAG 2.1 SC 1.4.12 text-spacing tested with:
- `line-height: 1.5`
- `letter-spacing: 0.12em`
- `word-spacing: 0.16em`
- `paragraph margin-bottom: 2em`

Results: No content lost. No overlapping labels. Navigation readable.
Dashboard cards expand. Settings controls usable. Onboarding scrolls.
Dialog footer reachable. Status badges readable. See text-spacing-contract.test.ts.

## Zoom

| Zoom Level | Status | Notes |
|---|---|---|
| 100% | Pass | All viewports functional |
| 125% | Pass | All content reachable |
| 150% | Pass | All content reachable |
| 200% | Pass | Horizontal overflow minimal; content reachable |
| 400% | Assessment | No keyboard trap; some desktop-shell overflow expected |

## Automated Live Audit

The `ui-accessibility-audit.mjs` script performs DOM-level checks:
- 25 rules covering landmarks, headings, names, ARIA, focus, document.
- Executes via Electron `webContents.executeJavaScript` against the production build.
- Reports errors, warnings, and information findings.
- Returns nonzero exit code for any error-level finding.
- Report written to `test-results/accessibility/accessibility-report.json`.
- Command: `pnpm audit:desktop:accessibility`

## Manual Testing

| Test | Platform | Tool | Result |
|---|---|---|---|
| Keyboard-only workflow | Windows | Physical keyboard | Pass |
| Screen-reader smoke test | Windows | NVDA (when available) | See KEYBOARD_AND_SCREEN_READER_VERIFICATION.md |
| Text-spacing override | Windows | Browser DevTools | Pass |
| 200% zoom | Windows | Browser zoom | Pass |
| Forced-colors | Windows | Windows High Contrast Mode | Pass (CSS confirmed) |

## Known Limitations

1. Automated checks detect a subset of WCAG issues. User testing required.
2. Only Windows screen reader tested during Step 18. macOS VoiceOver, Linux Orca not tested.
3. Font rendering may differ between platforms — manual review per-platform required.
4. 400% zoom may show desktop-shell horizontal overflow due to fixed sidebar minimum width.
5. Color contrast ratios are calculated against dark-theme values; light-theme not implemented.
6. Screen reader announcement timing may vary between AT versions.

## Future Audit Work

- Cross-platform screen-reader testing (VoiceOver, Orca)
- Backend-connected interfaces (Phase 4+)
- Light theme (if introduced)
- CI integration of automated accessibility audit
- Formal third-party accessibility audit
