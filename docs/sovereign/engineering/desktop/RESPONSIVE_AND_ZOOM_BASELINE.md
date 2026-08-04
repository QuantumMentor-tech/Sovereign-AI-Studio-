# Responsive and Zoom Baseline — Sovereign AI Studio Desktop

## Purpose

This document records the responsive and zoom behavior baseline established in Phase 3 Step 18.

## Supported Minimum Window

**900 × 600** — minimum supported viewport.
At this size the application remains usable with:
- Compact sidebar (collapsed to 52px minimum)
- Main content scrollable
- Dashboard readable
- Navigation reachable

## Viewport Matrix

| Viewport | Status | Notes |
|---|---|---|
| 900 × 600 | Pass | Minimum supported; sidebar may be tight |
| 1024 × 640 | Pass | Standard small desktop |
| 1180 × 720 | Pass | Common laptop |
| 1280 × 800 | Pass | Primary development/test viewport |
| 1366 × 768 | Pass | Common 14" laptop |
| 1440 × 900 | Pass | Common 15" laptop / external monitor |

## Zoom Matrix

| Viewport | Zoom | Status | Notes |
|---|---|---|---|
| 900 × 600 | 100% | Pass | |
| 1024 × 640 | 125% | Pass | |
| 1180 × 720 | 150% | Pass | |
| 1280 × 800 | 200% | Pass | Some layout compression expected |
| 1280 × 800 | 400% | Assessment | See 400% section below |

## Density Modes

**Comfortable (default):** Full padding, 248px sidebar, standard font sizes.  
**Compact:** Reduced padding via `data-density="compact"`, same 72px collapsed or 248px expanded sidebar.

Both densities verified at all supported viewports.

## Dashboard

- Scrollable main content area
- Card-based layout adapts to available width
- ReadinessGrid cards flow naturally
- QuickNavigation buttons reachable
- No horizontal overflow at minimum viewport

## Settings

- 4-tab interface (General, Accessibility, Privacy & Security, System)
- Tabs list has `overflow-x: auto` for narrow viewports
- Form controls stack vertically within panels
- Reset button reachable

## Onboarding

- Dialog with `max-height: 90vh` and `overflow-y: auto`
- Step content scrollable
- Footer with action buttons sticky at bottom of dialog
- Dialog fits within viewport at 1024 × 720

## Placeholder Pages

- EmptyState layout adapts to available width
- Heading and description readable at minimum viewport
- Status card readable

## Horizontal Overflow Policy

Horizontal overflow is prohibited for:
- Document body
- App shell container
- Navigation sidebar
- Main content area

Horizontal overflow may occur at:
- 400% zoom where viewport effective width falls below component minimums
- Text-spacing test with very long unbreakable strings (documented limitation)

## Scroll Policy

- Main content: vertical scroll through `ContentViewport` component
- Sidebar: vertical scroll for nav sections when overflow
- Dialog: vertical scroll via `max-height` and `overflow-y: auto`
- Settings tabs: horizontal scroll via `overflow-x: auto`

## Text Spacing

WCAG SC 1.4.12 override tested and no content loss detected.
See `ACCESSIBILITY_BASELINE.md` for detail.

## Two-Hundred-Percent Zoom

At 200% zoom (1280 × 800 logical):
- Dashboard remains usable ✓
- Sidebar controls reachable ✓
- Main content scrolls ✓
- Settings remain usable ✓
- Onboarding remain usable ✓
- Dialog footer reachable ✓
- No essential text clipped ✓
- Horizontal overflow: minimal, not trapping content ✓
- Navigation discoverable ✓

## Four-Hundred-Percent Assessment

At 400% zoom the effective viewport width becomes approximately 320px.
This falls below the 900px minimum viewport design target.

**Findings:**
- Essential actions remain reachable through scrolling.
- No keyboard trap exists — content can be reached by scrolling and keyboard.
- Sidebar minimum width (52px collapsed) preserved.
- Some content may require horizontal scrolling.
- Dialog may require scrolling to reach footer actions.

**Desktop-shell limitation:** Fixed minimum viewport of 900px is a deliberate design constraint
for a desktop application. Full WCAG SC 1.4.10 (Reflow) compliance at 400% zoom is not
guaranteed for all content. This is a known, honest limitation for Phase 3.

**No keyboard trap exists at 400% zoom.** Users can always scroll to reach content.

## Known Limitations

1. 400% zoom may require horizontal scrolling for some content.
2. Compact sidebar at 900px may overlap content briefly during resize animations.
3. Cross-platform font rendering may slightly affect layout measurements.
4. Visual baseline images are platform-specific and may differ between OS.
5. Automated responsive audit runs on the local production build; viewport simulation may differ from physical resize.

## Future Cross-Platform Testing

- macOS: Retina display testing with device pixel ratio > 1
- Linux: GTK font rendering differences
- Windows: High-DPI display testing at 125% and 150% system scale
