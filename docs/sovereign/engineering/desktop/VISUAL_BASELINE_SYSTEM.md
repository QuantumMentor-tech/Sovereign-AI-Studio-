# Visual Baseline System — Sovereign AI Studio Desktop

## Purpose

This document describes the dependency-free visual baseline system established in Phase 3 Step 18.
It explains how baselines are captured, stored, compared, and updated.

## Dependency-Free Architecture

The visual baseline system uses **zero external dependencies**. It uses only:
- Electron `BrowserWindow.webContents.capturePage()` for screenshot capture
- Electron `nativeImage` for PNG decoding, bitmap access, and image creation
- Node.js standard library for file I/O
- No Playwright, Puppeteer, pixelmatch, pngjs, Sharp, or Canvas packages

## Pipeline Diagram

```
Production Build
      ↓
Electron Audit Window
      ↓
Scenario Configuration
(viewport, route, density, motion, dialogs)
      ↓
Screenshot Capture
(webContents.capturePage())
      ↓
nativeImage Bitmap
(getBitmap() → RGBA buffer)
      ↓
Pixel Comparison
   ↙          ↘
Pass       Difference Artifacts
           (actual.png, expected.png, difference.png, result.json)
```

## Electron Capture

The `ui-visual-baseline.mjs` script:
1. Opens a hidden `BrowserWindow` with secure web preferences.
2. Loads the local production renderer via `file://`.
3. Waits for `data-sov-app-ready="true"` and `document.fonts.ready`.
4. Applies scenario-specific configuration (route, density, motion, dialogs).
5. Waits for layout stability via `requestIdleCallback`.
6. Captures via `webContents.capturePage()` → `nativeImage` → PNG buffer.
7. Writes PNG to the appropriate baseline or test-results directory.

## nativeImage Decoding

Electron `nativeImage.createFromPath(path)` decodes PNG files into:
- `getSize()` — `{ width, height }` in logical pixels
- `getBitmap()` — raw RGBA byte buffer (4 bytes per pixel)
- `toPNG()` — PNG-encoded buffer for writing

## Pixel Comparison

The `ui-pixel-compare.mjs` script operates on RGBA buffers from `getBitmap()`.

For each pixel:
```
dR = |expectedR - actualR|
dG = |expectedG - actualG|
dB = |expectedB - actualB|
dA = |expectedA - actualA|
maxCh = max(dR, dG, dB, dA)
isChanged = maxCh > maxChannelDiff
```

Metrics:
- `changedPixelRatio` = changedPixels / totalPixels
- `avgNormalizedDiff` = totalAbsDiff / (totalPixels × 4 × 255)
- `maxObservedChannelDiff` = maximum channel difference seen

## Thresholds

| Metric | Default | Notes |
|---|---|---|
| Max per-channel diff | 24 | Pixel is "changed" when any RGBA channel exceeds this |
| Max changed-pixel ratio | 0.01 | 1% of pixels may differ |
| Max avg normalized diff | 0.004 | Average difference normalized to [0,1] |

Dimension mismatch is an **immediate failure** regardless of thresholds.

Threshold changes require documentation and approval.
Do not raise thresholds to hide genuine regressions.

## Scenario Inventory

| ID | Viewport | Route | Density | Notes |
|---|---|---|---|---|
| dashboard-expanded | 1280×800 | home | comfortable | Runtime details visible |
| dashboard-compact | 900×600 | home | compact | Minimum viewport |
| settings-general | 1280×800 | settings | comfortable | General tab |
| onboarding-preferences | 1024×720 | home | comfortable | Dialog open, Interface step |
| models-placeholder | 1024×640 | models | comfortable | Placeholder page |

## Platform-Specific Baselines

Baselines are stored per platform and architecture:
```
tests/visual/baselines/
  win32-x64/          ← Windows x64 (Step 18 verified)
  darwin-arm64/       ← macOS Apple Silicon (pending)
  darwin-x64/         ← macOS Intel (pending)
  linux-x64/          ← Linux x64 (pending)
```

Do **not** copy baselines from one platform to another.
Missing cross-platform baselines are reported as limitations.

## Deterministic Controls

The capture process enforces:
- Production renderer build (local `file://` content only)
- No external network access (blocked at session level)
- Fixed device scale factor where supported
- Exact viewport dimensions
- Dark theme
- Reduced motion (`data-motion="reduced"`)
- `document.fonts.ready` awaited
- Application ready marker (`data-sov-app-ready="true"`) awaited
- Blinking carets hidden via injected style
- No hover states (no mouse interaction)
- No current timestamps or random values in captured content
- No private user data or system paths in captured content

## Baseline Update Policy

**Default mode:** Comparison-only. Baselines are never silently rewritten.

**Update requires:**
1. Explicit `--update-baselines` flag
2. Clean working tree
3. Passing type checks
4. Passing desktop tests
5. Passing production build
6. Current platform and architecture confirmed
7. Manual review of every captured image before staging

**Command:**
```bash
pnpm visual:desktop:update
```

## Difference Artifacts

On visual comparison failure, artifacts are written to:
```
test-results/visual/<scenario-id>/
  actual.png       ← screenshot from this run
  expected.png     ← committed baseline
  difference.png   ← highlighted diff image
  result.json      ← comparison metrics
```

**These files are ignored by Git** (see `.gitignore`).

**Difference image format:**
- Unchanged pixels → dim grayscale (40% brightness)
- Changed pixels → magenta highlight (255, 0, 128, 255)
- Dimensions match the compared images

## Commands

```bash
# Verify against baselines (never rewrites)
pnpm visual:desktop:verify

# Update baselines (requires --update-baselines flag)
pnpm visual:desktop:update

# Run single scenario
pnpm visual:desktop:verify --scenario dashboard-expanded

# Verbose output
pnpm visual:desktop:verify --verbose
```

## Review Requirements

Before committing updated baselines, a reviewer must confirm:
- Correct platform and architecture
- Correct Electron version
- Correct viewport dimensions
- Dark theme visible
- Expected route loaded
- Expected density applied
- Expected dialog or Settings tab visible
- No private information visible
- No clipped content
- No blank screen
- Correct typography
- Focus ring treatment correct
- Status badges readable
- Baseline metadata hash matches actual files

## Failure Classification

| Failure Type | Cause | Resolution |
|---|---|---|
| Dimension mismatch | Viewport or scale factor changed | Update baseline after approval |
| Changed-pixel ratio exceeded | Visual regression | Investigate and fix regression |
| Missing baseline | First run or new platform | Capture and approve baseline |
| Network blocked | External URL in renderer | Fix renderer to be fully local |
| Timeout | App ready marker not reached | Fix app initialization |

## Cross-Platform Limitations

- Font rendering differs between platforms (anti-aliasing, hinting).
- System UI elements (native title bar area) may differ.
- GPU compositing may produce sub-pixel differences.
- Thresholds may need per-platform tuning for anti-aliasing.
- Baselines must be captured on each platform independently.

## Security and Privacy

- No screenshots are uploaded or transmitted.
- No audit reports are uploaded or transmitted.
- All capture and comparison happens locally.
- Baseline images must not contain private desktop content (verified by reviewer).
- Difference artifacts are ignored by Git.

## CI Handoff

The visual baseline system is designed for local use in Phase 3.
CI integration is a Phase 4+ concern and requires:
- Headless Electron environment
- Reproducible platform environment
- Secure baseline artifact storage
- Approval workflow for baseline updates
