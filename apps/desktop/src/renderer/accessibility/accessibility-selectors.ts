/**
 * Accessibility selectors — stable data-sov-* attribute constants.
 * Used by the UI audit runner and visual-capture scripts.
 * Do NOT use test-only IDs that change semantics.
 * Do NOT expose sensitive runtime values through these selectors.
 */

// ---------------------------------------------------------------------------
// Application lifecycle
// ---------------------------------------------------------------------------

/** Marker applied after React has rendered and runtime info is stable. */
export const SEL_APP_READY       = '[data-sov-app-ready="true"]';

// ---------------------------------------------------------------------------
// Application shell regions
// ---------------------------------------------------------------------------

/** Root application shell container */
export const SEL_APP_SHELL       = '[data-sov-region="app-shell"]';

/** Primary navigation landmark (sidebar) */
export const SEL_MAIN_NAV        = '[data-sov-region="primary-nav"]';

/** Main content region */
export const SEL_MAIN_CONTENT    = '[data-sov-region="main-content"]';

/** Page-level heading (h1 or h2 acting as page heading) */
export const SEL_PAGE_HEADING    = '[data-sov-page-heading]';

/** Application status bar */
export const SEL_STATUS_BAR      = '[data-sov-region="status-bar"]';

// ---------------------------------------------------------------------------
// Product pages
// ---------------------------------------------------------------------------

/** Dashboard page section */
export const SEL_DASHBOARD       = '[data-sov-page="dashboard"]';

/** Settings page section */
export const SEL_SETTINGS        = '[data-sov-page="settings"]';

/** Onboarding dialog */
export const SEL_ONBOARDING_DIALOG = '[data-sov-dialog="onboarding"]';

// ---------------------------------------------------------------------------
// Interactive controls
// ---------------------------------------------------------------------------

/** Navigation route buttons in the sidebar */
export const SEL_ROUTE_BUTTONS   = '[data-sov-region="primary-nav"] button[data-sov-nav-item]';

/** Settings tab buttons */
export const SEL_SETTINGS_TABS   = '[data-sov-page="settings"] [role="tab"]';

// ---------------------------------------------------------------------------
// Live regions
// ---------------------------------------------------------------------------

/** Application-level route-change announcer */
export const SEL_ROUTE_ANNOUNCER = '[data-sov-live="route-announcer"]';

/** General application status live region */
export const SEL_STATUS_LIVE     = '[data-sov-live="app-status"]';

// ---------------------------------------------------------------------------
// Text-spacing test overlay
// ---------------------------------------------------------------------------

/**
 * Selector for the text-spacing test stylesheet injection.
 * This ID is used only in audit scripts — never in production markup.
 */
export const TEXT_SPACING_STYLE_ID = 'sov-text-spacing-override';

/**
 * WCAG 2.1 SC 1.4.12 — Text Spacing test properties.
 * Inject as a temporary stylesheet during audit; remove after.
 */
export const TEXT_SPACING_CSS = `
  * {
    line-height: 1.5 !important;
    letter-spacing: 0.12em !important;
    word-spacing: 0.16em !important;
  }
  p {
    margin-bottom: 2em !important;
  }
`;
