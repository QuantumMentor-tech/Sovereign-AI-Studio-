/**
 * Backend status announcer — Step 20.
 * Announces meaningful state transitions via a polite live region.
 * Does not announce repeated health success or unchanged states.
 */
import { useEffect, useRef, useState, type ReactElement } from 'react';
import type { BackendRendererStatus } from '../../shared/backend-contracts.js';
import { AccessibilityLiveRegion } from '../accessibility/accessibility-live-region.js';
import { useBackendStatus } from './backend-context.js';

/** Transitions that warrant an announcement. */
const ANNOUNCE_TRANSITIONS = new Set<BackendRendererStatus>([
  'ready', 'failed', 'degraded', 'unavailable',
]);

function getAnnouncement(
  prev: BackendRendererStatus | null,
  next: BackendRendererStatus,
): string {
  if (prev === next) return '';
  if (!ANNOUNCE_TRANSITIONS.has(next)) return '';

  switch (next) {
    case 'ready':       return prev === 'restarting' ? 'Python backend restarted successfully.' : 'Python backend is ready.';
    case 'degraded':    return 'Python backend connection is degraded.';
    case 'failed':      return 'Python backend has stopped.';
    case 'unavailable': return 'Python backend is unavailable in this environment.';
    default:            return '';
  }
}

export function BackendStatusAnnouncer(): ReactElement {
  const { status } = useBackendStatus();
  const prevStatusRef = useRef<BackendRendererStatus | null>(null);
  const [announcement, setAnnouncement] = useState('');

  useEffect(() => {
    const prev = prevStatusRef.current;
    const next = status.status;
    const msg = getAnnouncement(prev, next);
    prevStatusRef.current = next;
    if (msg) setAnnouncement(msg);
  }, [status.status]);

  return (
    <AccessibilityLiveRegion id="backend-status-announcer" message={announcement} />
  );
}
