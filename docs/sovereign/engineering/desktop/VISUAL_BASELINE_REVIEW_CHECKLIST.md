# Visual Baseline Review Checklist — Sovereign AI Studio Desktop

Complete every item before staging updated baseline images.

## Platform Verification

- [ ] Correct platform confirmed (e.g., `win32`)
- [ ] Correct architecture confirmed (e.g., `x64`)
- [ ] Correct Electron version confirmed (see `baseline-metadata.json`)
- [ ] Correct Chromium version confirmed
- [ ] `baseline-metadata.json` updated with capture information

## Capture Conditions

- [ ] Production build used (not development build)
- [ ] Local `file://` content only (no network access)
- [ ] Dark theme active (`data-theme="dark"` on root)
- [ ] Reduced motion applied (`data-motion="reduced"`)
- [ ] Fixed device scale factor (1.0)
- [ ] No external network requests during capture
- [ ] `data-sov-app-ready="true"` was awaited

## Each Scenario Reviewed

### dashboard-expanded (1280×800)

- [ ] Viewport is 1280×800
- [ ] Home/Dashboard route is displayed
- [ ] Comfortable density applied
- [ ] Sidebar is expanded (248px)
- [ ] Dashboard heading "Sovereign AI Studio" visible
- [ ] ReadinessGrid visible
- [ ] SetupChecklist visible
- [ ] Runtime details visible
- [ ] No onboarding dialog visible
- [ ] No clipped content
- [ ] No blank screen

### dashboard-compact (900×600)

- [ ] Viewport is 900×600
- [ ] Home/Dashboard route is displayed
- [ ] Compact density applied
- [ ] Sidebar visible
- [ ] Dashboard content visible
- [ ] No horizontal overflow
- [ ] No clipped content

### settings-general (1280×800)

- [ ] Viewport is 1280×800
- [ ] Settings route is displayed
- [ ] General tab is active
- [ ] Tab list visible (General, Accessibility, Privacy, System)
- [ ] Form controls visible and labeled
- [ ] No clipped content

### onboarding-preferences (1024×720)

- [ ] Viewport is 1024×720
- [ ] Dashboard visible in background
- [ ] Onboarding dialog is open
- [ ] Interface step content visible (Density, Motion, Runtime controls)
- [ ] Dialog footer with navigation buttons visible
- [ ] No clipped dialog actions

### models-placeholder (1024×640)

- [ ] Viewport is 1024×640
- [ ] Models placeholder route is displayed
- [ ] Placeholder heading "Models" visible
- [ ] Phase information visible
- [ ] No clipped content

## Privacy Review

- [ ] No username or home directory path visible
- [ ] No hostname or machine name visible
- [ ] No IP address visible
- [ ] No personal file paths visible
- [ ] No credentials or API keys visible
- [ ] No private documents visible in background
- [ ] Application content only (no desktop wallpaper, other windows)

## Quality Review

- [ ] Typography matches design system specifications
- [ ] Dark theme correct (no light theme leakage)
- [ ] No blank or white panels
- [ ] No icon rendering failures (no missing icons)
- [ ] Status badges display correctly
- [ ] Focus rings not accidentally visible in baseline (no focus states captured)
- [ ] Scrollbars in expected state

## Technical Review

- [ ] Image dimensions match scenario viewport specification
- [ ] File sizes are reasonable (not zero, not excessively large)
- [ ] Image hashes recorded in `baseline-metadata.json`
- [ ] Previous baseline preserved (available for rollback if needed)
- [ ] Git diff shows only the expected baseline files changed

## Approval

- [ ] Reviewer has confirmed all items above
- [ ] Completion report entry created
- [ ] Working tree clean before staging
- [ ] `git diff --cached` inspected before committing
