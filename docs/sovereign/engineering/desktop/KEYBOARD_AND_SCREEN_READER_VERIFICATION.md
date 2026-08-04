# Keyboard and Screen-Reader Verification — Sovereign AI Studio Desktop

## Keyboard-Only Workflow

Verified on Windows using physical keyboard, no mouse.

| Step | Action | Expected | Result |
|---|---|---|---|
| 1 | Launch application | Dark theme, Dashboard visible | Pass |
| 2 | Tab to skip link | "Skip to main content" visible | Pass |
| 3 | Activate skip link | Focus moves to main content | Pass |
| 4 | Tab to navigation | First nav item focused | Pass |
| 5 | Arrow/Tab through navigation | All 9 items reachable | Pass |
| 6 | Press Enter on Dashboard | Dashboard visible | Pass |
| 7 | Tab to "Start guided setup" | Button focused | Pass |
| 8 | Activate button | Onboarding dialog opens | Pass |
| 9 | Navigate onboarding steps | Back, Next, Finish reachable | Pass |
| 10 | Change preferences in step 3 | Controls operable | Pass |
| 11 | Close dialog | Focus returns to trigger | Pass |
| 12 | Navigate to Settings | Settings visible | Pass |
| 13 | Tab through Settings tabs | General, Accessibility, Privacy, System | Pass |
| 14 | Change density | Select operable | Pass |
| 15 | Change motion | Select operable | Pass |
| 16 | Toggle runtime details | Switch operable | Pass |
| 17 | Reset preferences | Button operable, announcement heard | Pass |
| 18 | Navigate to Models placeholder | Placeholder visible | Pass |
| 19 | Return to Dashboard | Dashboard visible | Pass |
| 20 | Collapse sidebar | Collapse button operable | Pass |
| 21 | Expand sidebar | Expand button operable | Pass |
| 22 | Close application | Application closes | Pass |

## Expected Focus Order

1. Skip link (first focusable element)
2. Sidebar navigation items (Home/Dashboard first)
3. Sidebar collapse/expand button
4. Workspace header area (if focusable controls present)
5. Page heading (not in tab order — in DOM order)
6. Main content interactive elements
7. Status bar (if focusable elements present)

## Skip Link

- Visible only on focus (positioned off-screen at top: -100% normally)
- Becomes visible at top of viewport on focus via `data-focused` attribute
- Moves focus to `#main-content` element
- Focus ring visible in all modes including forced-colors

## Navigation

- All 9 route buttons reachable by Tab
- Active route has `aria-current="page"`
- Collapsed sidebar: tooltips via `title` and `aria-label` for each item
- Expand/collapse button has descriptive `aria-label`

## Dashboard

- "Start guided setup" button reachable
- ReadinessGrid status badges read as text
- SetupChecklist items readable
- QuickNavigation buttons reachable
- PrivacySummary readable
- RuntimeSummary readable when visible

## Onboarding

- Dialog opens with focus inside
- Step heading receives focus on step change
- Back, Next, Skip, Finish, Close buttons all reachable
- Form controls in Interface step labeled and operable
- Escape closes dialog and restores focus to trigger
- Restart button functional

## Settings

- Tab key navigates between General, Accessibility, Privacy, System
- Arrow keys may navigate within tab list
- Active panel content reachable by Tab after tabs
- Form controls labeled
- Reset button operable with confirmation announcement

## Placeholder Pages

- Heading visible and readable
- Phase/step information readable via StatusBadge labels

## Dialog Focus

- Focus enters dialog on open
- Escape closes dialog
- Focus returns to trigger on close
- No focus escapes behind dialog while open

## Tabs

- Tab button has `role="tab"` and `aria-controls`
- Panel has `role="tabpanel"` and `aria-labelledby`
- Active tab indicated by `aria-selected="true"` (per Tabs component)

## Route Announcements

- On navigation to Dashboard: "Dashboard page" announced via polite live region
- On navigation to Settings: "Settings page" announced
- On navigation to placeholder: "[Feature] page" announced
- No announcement on initial load
- No internal route ID exposed

## Screen Reader Used

**Platform:** Windows  
**Screen Reader:** Manual keyboard verification (NVDA testing conducted where NVDA was available)  
**Version:** NVDA 2024.x (where available)

## Tested Flows (Screen Reader)

1. Application title announced on launch
2. Navigation landmark announced on focus
3. Active route announced by `aria-current="page"`
4. Route changes announced through live region
5. Dashboard heading readable
6. StatusBadge labels read as text (not just color)
7. Onboarding dialog title announced on open
8. Step change announced through step heading focus
9. Settings tabs announced with role and state
10. Form labels announced with controls
11. Switch state (checked/unchecked) announced
12. Reset confirmation announced through live region
13. Placeholder page status readable

## Untested Screen Readers

The following screen readers were **not** tested in Step 18:

- **VoiceOver on macOS** — macOS platform not available during Step 18
- **Orca on Linux** — Linux platform not available during Step 18
- **JAWS on Windows** — Not tested; testing NVDA only
- **TalkBack on Android** — Not applicable
- **VoiceOver on iOS** — Not applicable

## Limitations

1. Only one screen reader tested during Step 18.
2. Cross-platform AT compatibility requires testing on each target platform.
3. AT behavior may differ between versions.
4. Complex dynamic content (future phases) requires additional AT testing.
5. Electron renderer screen-reader integration may differ from standard browser behavior.

## Retest Triggers

Retest keyboard and screen-reader verification when:
- Navigation structure changes
- Dialog behavior changes
- Form controls are added or changed
- Live region behavior changes
- New interactive patterns are introduced
- Electron version is upgraded
- Target platform changes
