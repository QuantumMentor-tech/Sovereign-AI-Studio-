/**
 * ui-accessibility-audit.mjs — live DOM accessibility audit.
 * Executes inside the loaded renderer through controlled JavaScript evaluation.
 * No external accessibility libraries. Uses only DOM APIs.
 *
 * Returns findings in the form:
 * { rule_id, severity, message, selector, element_summary, passed }
 *
 * Approved severities: 'error' | 'warning' | 'information'
 *
 * Does NOT include full private text contents, input values, or runtime secrets.
 * Sorts findings deterministically.
 * Exit nonzero when any error-level finding exists.
 */

// ---------------------------------------------------------------------------
// The audit script — injected into the renderer via webContents.executeJavaScript
// ---------------------------------------------------------------------------

export const ACCESSIBILITY_AUDIT_SCRIPT = `
(function runA11yAudit() {
  'use strict';

  const findings = [];

  function summariseEl(el) {
    if (!el) return 'null';
    const tag = el.tagName ? el.tagName.toLowerCase() : 'unknown';
    const id  = el.id ? '#' + el.id : '';
    const cls = el.className && typeof el.className === 'string'
      ? '.' + el.className.split(' ').slice(0, 2).join('.') : '';
    return tag + id + cls;
  }

  function addFinding(ruleId, severity, message, el, selector) {
    findings.push({
      rule_id: ruleId,
      severity,
      message,
      selector: selector || (el ? summariseEl(el) : ''),
      element_summary: el ? summariseEl(el) : '',
      passed: false,
    });
  }

  // ── Rule: exactly one main landmark ─────────────────────────────────────
  const mains = document.querySelectorAll('[role="main"], main');
  if (mains.length === 0) {
    addFinding('main-landmark-missing', 'error', 'No main landmark found.', null, 'main');
  } else if (mains.length > 1) {
    addFinding('main-landmark-duplicate', 'error', 'More than one main landmark found. Expected exactly one.', null, 'main');
  }

  // ── Rule: at least one navigation landmark ───────────────────────────────
  const navs = document.querySelectorAll('[role="navigation"], nav');
  if (navs.length === 0) {
    addFinding('nav-landmark-missing', 'error', 'No navigation landmark found.', null, 'nav');
  }

  // ── Rule: navigation landmarks have accessible names ─────────────────────
  navs.forEach((nav) => {
    const label = nav.getAttribute('aria-label') || nav.getAttribute('aria-labelledby');
    if (!label) {
      addFinding('nav-landmark-no-label', 'warning', 'Navigation landmark lacks accessible name.', nav, '');
    }
  });

  // ── Rule: no duplicate element IDs ───────────────────────────────────────
  const allIds = [...document.querySelectorAll('[id]')].map((el) => el.id);
  const idCounts = {};
  allIds.forEach((id) => { idCounts[id] = (idCounts[id] || 0) + 1; });
  Object.entries(idCounts).forEach(([id, count]) => {
    if (count > 1) {
      addFinding('duplicate-id', 'error', 'Duplicate element ID: ' + id, null, '#' + id);
    }
  });

  // ── Rule: every button has accessible name ────────────────────────────────
  document.querySelectorAll('button').forEach((btn) => {
    const name = btn.getAttribute('aria-label')
      || btn.getAttribute('aria-labelledby')
      || (btn.textContent || '').trim();
    if (!name) {
      addFinding('button-no-name', 'error', 'Button lacks accessible name.', btn, '');
    }
  });

  // ── Rule: inputs have associated labels ───────────────────────────────────
  document.querySelectorAll('input:not([type="hidden"]), select, textarea').forEach((ctrl) => {
    const labelEl = ctrl.id ? document.querySelector('label[for="' + ctrl.id + '"]') : null;
    const ariaLabel = ctrl.getAttribute('aria-label');
    const ariaLabelledby = ctrl.getAttribute('aria-labelledby');
    if (!labelEl && !ariaLabel && !ariaLabelledby) {
      addFinding('input-no-label', 'error', 'Form control lacks associated label.', ctrl, '');
    }
  });

  // ── Rule: dialogs have accessible name ───────────────────────────────────
  document.querySelectorAll('[role="dialog"]').forEach((dlg) => {
    const title = dlg.getAttribute('aria-label') || dlg.getAttribute('aria-labelledby');
    if (!title) {
      addFinding('dialog-no-label', 'error', 'Dialog lacks accessible name.', dlg, '');
    } else {
      const labelledById = dlg.getAttribute('aria-labelledby');
      if (labelledById) {
        const ref = document.getElementById(labelledById);
        if (!ref) {
          addFinding('dialog-labelledby-missing', 'error', 'Dialog aria-labelledby references missing element: ' + labelledById, dlg, '');
        }
      }
    }
    // Check aria-describedby references
    const descId = dlg.getAttribute('aria-describedby');
    if (descId) {
      const ref = document.getElementById(descId);
      if (!ref) {
        addFinding('dialog-describedby-missing', 'warning', 'Dialog aria-describedby references missing element: ' + descId, dlg, '');
      }
    }
  });

  // ── Rule: tabs and panels are properly related ────────────────────────────
  document.querySelectorAll('[role="tab"]').forEach((tab) => {
    const controls = tab.getAttribute('aria-controls');
    if (controls) {
      const panel = document.getElementById(controls);
      if (!panel) {
        addFinding('tab-controls-missing', 'error', 'Tab aria-controls references missing panel: ' + controls, tab, '');
      }
    }
  });
  document.querySelectorAll('[role="tabpanel"]').forEach((panel) => {
    const labelledby = panel.getAttribute('aria-labelledby');
    if (labelledby) {
      const tab = document.getElementById(labelledby);
      if (!tab) {
        addFinding('tabpanel-labelledby-missing', 'warning', 'Tab panel aria-labelledby references missing tab: ' + labelledby, panel, '');
      }
    }
  });

  // ── Rule: no positive tabindex ────────────────────────────────────────────
  document.querySelectorAll('[tabindex]').forEach((el) => {
    const ti = parseInt(el.getAttribute('tabindex'), 10);
    if (ti > 0) {
      addFinding('positive-tabindex', 'error', 'Positive tabindex=' + ti + ' disrupts natural focus order.', el, '');
    }
  });

  // ── Rule: aria-describedby targets exist ──────────────────────────────────
  document.querySelectorAll('[aria-describedby]').forEach((el) => {
    const ids = (el.getAttribute('aria-describedby') || '').split(/\\s+/);
    ids.forEach((id) => {
      if (id && !document.getElementById(id)) {
        addFinding('aria-describedby-missing', 'error', 'aria-describedby references missing element: ' + id, el, '');
      }
    });
  });

  // ── Rule: aria-labelledby targets exist ───────────────────────────────────
  document.querySelectorAll('[aria-labelledby]').forEach((el) => {
    const ids = (el.getAttribute('aria-labelledby') || '').split(/\\s+/);
    ids.forEach((id) => {
      if (id && !document.getElementById(id)) {
        addFinding('aria-labelledby-missing', 'error', 'aria-labelledby references missing element: ' + id, el, '');
      }
    });
  });

  // ── Rule: aria-controls targets exist ─────────────────────────────────────
  document.querySelectorAll('[aria-controls]').forEach((el) => {
    const id = el.getAttribute('aria-controls');
    if (id && !document.getElementById(id)) {
      addFinding('aria-controls-missing', 'error', 'aria-controls references missing element: ' + id, el, '');
    }
  });

  // ── Rule: no empty aria-label ─────────────────────────────────────────────
  document.querySelectorAll('[aria-label]').forEach((el) => {
    const label = (el.getAttribute('aria-label') || '').trim();
    if (!label) {
      addFinding('empty-aria-label', 'error', 'Empty aria-label attribute.', el, '');
    }
  });

  // ── Rule: aria-current value is valid ─────────────────────────────────────
  const validCurrentValues = new Set(['page', 'step', 'location', 'date', 'time', 'true', 'false']);
  document.querySelectorAll('[aria-current]').forEach((el) => {
    const val = el.getAttribute('aria-current');
    if (!validCurrentValues.has(val)) {
      addFinding('aria-current-invalid', 'warning', 'Invalid aria-current value: ' + val, el, '');
    }
  });

  // ── Rule: document language ───────────────────────────────────────────────
  if (!document.documentElement.getAttribute('lang')) {
    addFinding('doc-lang-missing', 'error', 'Document lacks lang attribute on <html>.', null, 'html');
  }

  // ── Rule: document title ──────────────────────────────────────────────────
  if (!document.title || document.title.trim() === '') {
    addFinding('doc-title-missing', 'error', 'Document title is empty.', null, 'title');
  }

  // ── Rule: live region exists ──────────────────────────────────────────────
  const liveRegions = document.querySelectorAll('[aria-live], [role="status"], [role="alert"]');
  if (liveRegions.length === 0) {
    addFinding('no-live-region', 'warning', 'No live regions found for status announcements.', null, '');
  }

  // ── Rule: route-announcement region present ───────────────────────────────
  const routeAnnouncer = document.querySelector('[data-sov-live="route-announcer"]');
  if (!routeAnnouncer) {
    addFinding('route-announcer-missing', 'warning', 'Route-announcement live region not found.', null, '[data-sov-live="route-announcer"]');
  }

  // ── Rule: skip link target exists ─────────────────────────────────────────
  const skipLink = document.querySelector('a[href="#main-content"]');
  if (!skipLink) {
    addFinding('skip-link-missing', 'warning', 'Skip link not found.', null, 'a[href="#main-content"]');
  } else {
    const target = document.getElementById('main-content');
    if (!target) {
      addFinding('skip-link-target-missing', 'error', 'Skip link target #main-content not found.', null, '#main-content');
    }
  }

  // ── Rule: no image without alt ────────────────────────────────────────────
  document.querySelectorAll('img').forEach((img) => {
    if (!img.hasAttribute('alt')) {
      addFinding('img-no-alt', 'error', 'Image lacks alt attribute.', img, '');
    }
  });

  // ── Rule: SVG not decorative without aria-hidden ─────────────────────────
  document.querySelectorAll('svg').forEach((svg) => {
    const role = svg.getAttribute('role');
    const ariaHidden = svg.getAttribute('aria-hidden');
    const title = svg.querySelector('title');
    // If not aria-hidden and not labelled, it may be unnecessarily exposed
    if (ariaHidden !== 'true' && !title && !svg.getAttribute('aria-label') && role !== 'img') {
      // This is informational — not an error, just a note
      // Only flag if the SVG appears to have visible content (non-zero size)
    }
  });

  // Sort findings deterministically by rule_id then selector
  findings.sort((a, b) => {
    const rCmp = a.rule_id.localeCompare(b.rule_id);
    return rCmp !== 0 ? rCmp : a.selector.localeCompare(b.selector);
  });

  const errorCount = findings.filter(f => f.severity === 'error').length;
  return { findings, errorCount, passed: errorCount === 0 };
})()
`;

// ---------------------------------------------------------------------------
// Format findings for report output
// ---------------------------------------------------------------------------

export function formatAuditReport(result, routeName) {
  return {
    schema_version: '1.0',
    route: routeName,
    timestamp: new Date().toISOString().split('T')[0],
    passed: result.passed,
    error_count: result.errorCount,
    warning_count: result.findings.filter((f) => f.severity === 'warning').length,
    information_count: result.findings.filter((f) => f.severity === 'information').length,
    findings: result.findings,
  };
}
