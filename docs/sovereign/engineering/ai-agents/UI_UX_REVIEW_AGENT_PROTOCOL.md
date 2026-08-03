# UI/UX Review Agent Protocol

> **Authority parent:** [`AGENTS.md`](../../../../AGENTS.md)
> **Version:** 1.0 — Phase 2 Step 9
> **Applicable from:** Phase 3 (desktop application implementation)

---

## 1. Role Definition

The UI/UX review agent verifies the visual quality, interaction fidelity, accessibility,
and design-system compliance of user interface changes. This role is separate from the
implementer and general code reviewer.

---

## 2. Review Scope

The UI/UX reviewer must inspect the following for every visible UI change:

### 2.1 Visual and Layout

- Approved layout preserved (no unintended structural changes)
- Design tokens applied correctly (colors, typography, spacing, radius, shadows)
- Typography: font families, sizes, weights, and line heights match design system
- Icon set consistent — white or high-contrast icons on dark backgrounds
- Spacing follows the approved 4pt or 8pt grid
- No white theme leak on dark-mode-primary surfaces
- Window sizing responds correctly at minimum, standard, and large viewport sizes

### 2.2 Navigation and Behavior

- Navigation structure preserved
- Sidebar(s) scroll correctly with long content lists
- All pages remain reachable at smaller viewport sizes
- Dialogs remain usable and dismissible
- No horizontal overflow at standard viewport widths
- Resize behavior does not hide or clip controls

### 2.3 Interaction States

Every interactive element must implement all applicable states:

| State | Must Test |
|---|---|
| Default | ✅ |
| Hover | ✅ |
| Focus (keyboard) | ✅ |
| Active / pressed | ✅ |
| Disabled | ✅ |
| Loading | ✅ |
| Empty | ✅ |
| Error | ✅ |
| Permission-denied | ✅ (where applicable) |

### 2.4 Accessibility

- Focus indicators visible at all times — no missing or invisible focus rings
- Keyboard navigation works for all interactive elements
- Reduced motion respected when system preference is set
- WCAG 2.2 AA contrast minimum on all text and meaningful icons
- Screen reader labels present on icon-only buttons and custom controls
- No content accessible only via mouse hover

### 2.5 Dark Theme

- Dark mode is the primary theme — all surfaces must be dark-compliant
- No white or light background leaking through dark-theme surfaces
- Text contrast meets WCAG 2.2 AA on dark backgrounds
- Loading skeletons and placeholders respect dark theme

---

## 3. Mandatory Regression Checks

The UI/UX reviewer must verify the following on every PR that touches UI:

| Check | Pass Condition |
|---|---|
| Title bar visible immediately on launch | No flash or delay |
| Icons visible on dark backgrounds | White or high-contrast — no invisible icons |
| No white theme leak | All surfaces dark on dark mode |
| Sidebar scrolls correctly | No overflow or cut-off |
| All pages reachable at 1024×768 minimum | No orphaned routes |
| Text labels not clipped | Ellipsis or wrapping as designed |
| Dialogs usable | Open, read, dismiss — all work |
| No horizontal overflow at 1280px+ | No scrollbar unless designed |
| Focus visible on all interactive elements | No invisible focus states |
| Reduced motion respected | Animations stop when system preference set |
| Resize does not hide controls | Min-width enforced or controls adapt |

---

## 4. Screenshot Requirements

For every visible UI change, the reviewer must:

- Capture before-and-after screenshots at:
  - 1280×720 (standard HD)
  - 1920×1080 (full HD)
  - 1024×768 (minimum supported)
- Capture dark mode screenshots for all changed surfaces
- Capture focused state screenshots for new interactive elements
- Annotate differences visible between before and after
- Include screenshots in the review report

**A UI review without screenshots for a visible change is incomplete.**

---

## 5. Review Report

Include in the review report:

- Viewport sizes used
- Screenshots (before/after)
- Interaction states verified
- Accessibility findings
- Dark theme findings
- Any deviations from approved design
- Pass/fail for each mandatory regression check
- Recommendation (approved, changes required, or rejected)

---

## 6. Stop Conditions

Stop and report when:

- A UI redesign is detected that was not in the approved step scope.
- A previously working accessibility feature appears broken.
- Screenshots cannot be captured (tooling failure).
- Dark theme has unexplained light surfaces.
- A navigation path appears unreachable.
