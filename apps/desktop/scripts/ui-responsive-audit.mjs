/**
 * ui-responsive-audit.mjs — responsive-layout audit implementation.
 * For each viewport and zoom scenario:
 * - Measures document bounds
 * - Detects horizontal overflow
 * - Detects zero-sized controls
 * - Detects viewport-external controls
 * - Records scroll-container status
 * Returns a deterministic JSON report.
 */

// ---------------------------------------------------------------------------
// Viewport-measurement script — injected into renderer
// ---------------------------------------------------------------------------

export function makeResponsiveAuditScript(viewportWidth, viewportHeight) {
  return `
  (function() {
    'use strict';
    const vw = ${viewportWidth};
    const vh = ${viewportHeight};
    const results = [];

    function addResult(checkId, passed, severity, message, selector, measured) {
      results.push({ check_id: checkId, passed, severity, message, selector, measured: measured || null });
    }

    // ── Document overflow ──────────────────────────────────────────────────
    const docWidth = Math.max(
      document.body.scrollWidth,
      document.documentElement.scrollWidth,
      document.body.offsetWidth,
      document.documentElement.offsetWidth
    );
    const hasHorizontalOverflow = docWidth > vw + 2; // 2px tolerance
    addResult(
      'document-horizontal-overflow',
      !hasHorizontalOverflow,
      hasHorizontalOverflow ? 'error' : 'information',
      hasHorizontalOverflow ? 'Document width ' + docWidth + 'px exceeds viewport ' + vw + 'px' : 'OK',
      'body',
      { docWidth, viewportWidth: vw }
    );

    // ── App shell bounds ───────────────────────────────────────────────────
    const appShell = document.querySelector('[data-sov-region="app-shell"]');
    if (appShell) {
      const rect = appShell.getBoundingClientRect();
      const shellOverflow = rect.width > vw + 2;
      addResult(
        'app-shell-overflow',
        !shellOverflow,
        shellOverflow ? 'error' : 'information',
        shellOverflow ? 'App shell width ' + rect.width + 'px exceeds viewport' : 'OK',
        '[data-sov-region="app-shell"]',
        { width: rect.width, viewportWidth: vw }
      );
    }

    // ── Main content reachable ─────────────────────────────────────────────
    const mainContent = document.getElementById('main-content');
    if (mainContent) {
      const rect = mainContent.getBoundingClientRect();
      const isReachable = rect.width > 0 && rect.height > 0 && rect.left < vw && rect.top < vh;
      addResult(
        'main-content-reachable',
        isReachable,
        isReachable ? 'information' : 'error',
        isReachable ? 'OK' : 'Main content not reachable',
        '#main-content',
        { width: rect.width, height: rect.height, left: rect.left, top: rect.top }
      );
    }

    // ── Navigation reachable ───────────────────────────────────────────────
    const nav = document.querySelector('[aria-label="Primary navigation"]');
    if (nav) {
      const rect = nav.getBoundingClientRect();
      const isVisible = rect.width > 0 && rect.height > 0;
      const isInViewport = rect.left < vw;
      addResult(
        'navigation-reachable',
        isVisible && isInViewport,
        isVisible && isInViewport ? 'information' : 'error',
        isVisible && isInViewport ? 'OK' : 'Navigation not reachable at this viewport',
        'nav[aria-label="Primary navigation"]',
        { width: rect.width, left: rect.left }
      );
    }

    // ── Zero-sized interactive controls ───────────────────────────────────
    const interactives = document.querySelectorAll('button:not([disabled]), a[href], input, select, textarea');
    let zeroSizedCount = 0;
    interactives.forEach((el) => {
      const rect = el.getBoundingClientRect();
      // Only check visible elements
      if (window.getComputedStyle(el).display !== 'none' &&
          window.getComputedStyle(el).visibility !== 'hidden') {
        if (rect.width === 0 || rect.height === 0) {
          zeroSizedCount++;
        }
      }
    });
    addResult(
      'zero-sized-controls',
      zeroSizedCount === 0,
      zeroSizedCount === 0 ? 'information' : 'error',
      zeroSizedCount === 0 ? 'OK' : zeroSizedCount + ' zero-sized interactive controls found',
      'button, a[href], input, select, textarea',
      { count: zeroSizedCount }
    );

    // ── Dialog footer reachable (if dialog is open) ───────────────────────
    const dialogFooter = document.querySelector('.sov-dialog__footer');
    if (dialogFooter) {
      const rect = dialogFooter.getBoundingClientRect();
      // Footer must be within vertical viewport (dialog may scroll but footer should be visible)
      const footerVisible = rect.bottom <= vh + 10; // 10px tolerance for scrollable dialogs
      addResult(
        'dialog-footer-reachable',
        footerVisible,
        footerVisible ? 'information' : 'warning',
        footerVisible ? 'OK' : 'Dialog footer extends below viewport. Actions may need scrolling.',
        '.sov-dialog__footer',
        { bottom: rect.bottom, viewportHeight: vh }
      );
    }

    // ── Settings tabs reachable (if on settings page) ─────────────────────
    const settingsTabs = document.querySelectorAll('[data-sov-page="settings"] [role="tab"]');
    settingsTabs.forEach((tab) => {
      const rect = tab.getBoundingClientRect();
      const visible = rect.width > 0 && rect.height > 0 && rect.right <= vw + 2;
      if (!visible) {
        addResult(
          'settings-tab-reachable',
          false,
          'error',
          'Settings tab extends beyond viewport: ' + (tab.textContent || '').trim().slice(0, 20),
          '[role="tab"]',
          { right: rect.right, viewportWidth: vw }
        );
      }
    });
    if (settingsTabs.length > 0) {
      addResult(
        'settings-tabs-count',
        true,
        'information',
        settingsTabs.length + ' settings tabs found',
        '[data-sov-page="settings"] [role="tab"]',
        { count: settingsTabs.length }
      );
    }

    // ── Scroll container validation ────────────────────────────────────────
    const contentViewport = document.querySelector('[data-sov-region="main-content"]');
    if (contentViewport) {
      const style = window.getComputedStyle(contentViewport);
      const hasOverflow = style.overflowY === 'auto' || style.overflowY === 'scroll';
      addResult(
        'main-content-scroll-container',
        hasOverflow,
        hasOverflow ? 'information' : 'warning',
        hasOverflow ? 'OK' : 'Main content area may not scroll properly',
        '[data-sov-region="main-content"]',
        { overflowY: style.overflowY }
      );
    }

    const errorCount   = results.filter(r => !r.passed && r.severity === 'error').length;
    const warningCount = results.filter(r => !r.passed && r.severity === 'warning').length;
    return { results, errorCount, warningCount, passed: errorCount === 0 };
  })()
  `;
}

// ---------------------------------------------------------------------------
// Format responsive report
// ---------------------------------------------------------------------------

export function formatResponsiveReport(result, viewport, zoomFactor, routeName) {
  return {
    schema_version: '1.0',
    route: routeName,
    viewport: { width: viewport.width, height: viewport.height },
    zoom_factor: zoomFactor,
    timestamp: new Date().toISOString().split('T')[0],
    passed: result.passed,
    error_count: result.errorCount,
    warning_count: result.warningCount,
    results: result.results || [],
  };
}
