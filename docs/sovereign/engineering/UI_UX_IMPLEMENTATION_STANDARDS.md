# UI/UX Implementation Standards

> **Status:** Defined — Phase 2 Step 8
> **See also:** `docs/sovereign/architecture/adr/ADR-001-DESKTOP-FRAMEWORK.md`

---

## 1. Design System Foundation

All Sovereign AI Studio UI must use the central design system (`packages/design-system/`).

**Required design tokens (defined in Phase 3):**
- Color system (semantic colors: primary, danger, warning, success, neutral)
- Typography scale (font family, sizes, weights, line heights)
- Spacing scale (margin, padding, gap in consistent multiples)
- Border radius scale (sharp, subtle, rounded, full)
- Elevation / shadow scale
- Icon library (single source, consistent visual weight)
- Motion and animation tokens (durations, easing curves)

**Dark theme is the primary theme.** All components must be designed for dark mode first.
Light theme support may be added later as an explicit theme option.

---

## 2. Mandatory Interaction States

Every interactive element must visually handle all applicable states:

| State | Description | Visual requirement |
|---|---|---|
| Default | Normal resting state | Clear, readable |
| Hover | Cursor over the element | Visible change (color, border, shadow) |
| Focus | Element has keyboard focus | Visible focus ring — **never invisible** |
| Active | Element being clicked/pressed | Depressed visual |
| Selected | Element is currently selected | Clear selection indicator |
| Disabled | Element cannot be interacted with | Reduced opacity, not clickable |
| Loading | Operation in progress | Spinner or skeleton state |
| Empty | Container has no content | Placeholder with helpful guidance |
| Error | Input or operation failed | Red/danger indicator with message |
| Warning | Non-blocking concern | Yellow/warning indicator |
| Success | Operation completed | Green/success indicator |
| Permission required | User needs to grant access | Clear prompt for approval |
| Offline | No external connectivity | Indicator of offline state |
| Cancelled | Operation was cancelled | Visual confirmation |

**Forbidden:** States that silently disappear, that render as blank space, or that are
indistinguishable from another state.

---

## 3. Responsive Rules

The desktop application must remain usable at the minimum supported window size.

**Required tests at minimum window size:**
- Primary navigation is visible and accessible
- Scrollable areas have visible scroll indicators
- Window title bar is visible and functional
- No critical controls are hidden or clipped
- Pages do not exhibit horizontal overflow
- Modal dialogs fit within the viewport
- Form fields are usable and legible
- Long text truncates gracefully with tooltip access to full text

---

## 4. Known Regression Protections

These specific issues have been observed in Electron applications and must be explicitly
tested and prevented:

| Issue | Test requirement |
|---|---|
| Title bar invisible until resize | Visual regression test at startup |
| Black icons on dark backgrounds | Contrast test with dark theme active |
| White panels in dark mode | Dark theme visual regression |
| Missing side-panel scrollbars | Scroll area testing with overflow content |
| Pages hidden in small windows | Minimum window size test |
| Navigation names clipped | Overflow test at minimum width |
| Missing focus indicators | Keyboard navigation audit |
| Broken modal scrolling | Modal with long content test |
| Components disappearing after resize | Resize event test |
| Unreadable disabled states | Contrast audit on disabled elements |

---

## 5. Accessibility Requirements

Target: **WCAG 2.2 AA** for all primary user workflows.

> Note: Full WCAG 2.2 AA validation requires manual testing with assistive technologies
> and expert review. Automated checks are necessary but not sufficient.

**Required:**
- All interactive elements are keyboard operable
- Focus order is logical and visible
- All images and icons have accessible names (`aria-label` or `alt`)
- Form fields have associated labels
- Error messages are accessible to screen readers
- Color is not the only means of conveying information
- Text contrast meets 4.5:1 minimum (3:1 for large text)
- Animations respect `prefers-reduced-motion`
- Dynamic content updates use `aria-live` regions where appropriate
- Dialogs trap focus correctly and release on close

**Keyboard navigation requirements:**
- Tab order follows visual layout
- Escape closes modal dialogs
- Arrow keys navigate within composite widgets (menus, lists, tabs)
- Enter and Space activate buttons and interactive elements

---

## 6. Visual Regression Baselines

Visual regression testing is **required** before any visual change ships.

**Process:**
1. Before a UI change: run the visual regression suite to capture baseline screenshots
2. After implementing the UI change: run the suite again and review diffs
3. Approve changed screenshots only for intentional visual changes
4. Reject screenshots that show unintended regressions

**Baseline storage:** `apps/desktop/tests/visual/baselines/`

**Major pages requiring baselines:**
- Dashboard / main view
- Chat workspace
- Agent workspace
- Model management panel
- Settings pages (general, providers, privacy, memory)
- Model Lab workspace
- Approval dialog variants
- Error state views
- Empty state views

---

## 7. Approval Dialogs

Approval dialogs (shown before consequential agent actions) must:
- Clearly describe what is about to happen
- Show what data will be affected
- Show the agent and tool requesting the action
- Provide a clear "Approve" and "Reject" option
- Be keyboard operable (focus starts on Reject by default for destructive actions)
- Not auto-dismiss without user action
- Show a cancellation option for running operations

---

## 8. Performance Perception Rules

UI interactions must feel responsive regardless of backend processing time:

- Show loading state within 100ms of any user action that triggers backend work
- Provide progress indication for operations longer than 500ms
- Never block the UI thread with synchronous operations
- Streaming token output must appear incrementally, not all at once at the end
- Cancel button must be responsive even during active generation
