# Sovereign AI Studio — Visual Baselines

This directory contains the platform-specific visual baseline images for the desktop application.

## Structure

```
tests/visual/
  baseline-manifest.json          — Policy, thresholds, scenario list
  README.md                       — This file
  baselines/
    win32-x64/                    — Windows x64 baselines
      dashboard-expanded.png
      dashboard-compact.png
      settings-general.png
      onboarding-preferences.png
      models-placeholder.png
      baseline-metadata.json
    darwin-arm64/                 — macOS Apple Silicon (pending)
    linux-x64/                    — Linux x64 (pending)
```

## Scenarios

| ID                      | Viewport   | Route    | Notes                         |
|-------------------------|------------|----------|-------------------------------|
| dashboard-expanded      | 1280×800   | home     | Comfortable density           |
| dashboard-compact       | 900×600    | home     | Compact density, min viewport |
| settings-general        | 1280×800   | settings | General tab                   |
| onboarding-preferences  | 1024×720   | home     | Onboarding dialog open        |
| models-placeholder      | 1024×640   | models   | Placeholder page              |

## Comparison Thresholds

| Metric                    | Default  |
|---------------------------|----------|
| Max per-channel diff      | 24       |
| Max changed-pixel ratio   | 0.01     |
| Max avg normalized diff   | 0.004    |

## Commands

```bash
# Verify against baselines (comparison only — never rewrites)
pnpm visual:desktop:verify

# Update baselines (requires explicit flag and clean tree)
pnpm visual:desktop:update
```

## Update Policy

Baseline updates require:
1. Clean working tree
2. Exact approved tool versions
3. Passing type checks and tests
4. Passing production build
5. Explicit `--update-baselines` flag
6. Manual review of every captured image
7. No private content in images
8. Completion report entry

**Baselines are never silently rewritten during ordinary test runs or builds.**

## Missing Platform Baselines

Cross-platform baselines must be captured on each platform individually.
Do not copy baselines from one platform to another.
Missing baselines are reported as limitations, not fabricated.

## Diff Artifacts

On visual failure, temporary artifacts are written to:
```
test-results/visual/<scenario-id>/
  actual.png
  expected.png
  difference.png
  result.json
```

These files are ignored by Git (see `.gitignore`).
