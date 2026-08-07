/**
 * Health status announcer — Step 24.
 * Announces transitions to unhealthy/degraded/recovery.
 * Avoids announcing every scheduled poll.
 */
import { useEffect, useRef, type ReactElement } from 'react';
import { AccessibilityLiveRegion } from '../accessibility/accessibility-live-region.js';
import type { HealthStatus } from '../../shared/health-contracts.js';

interface HealthStatusAnnouncerProps {
  readonly status: HealthStatus;
}

export function HealthStatusAnnouncer({ status }: HealthStatusAnnouncerProps): ReactElement {
  const prevRef = useRef<HealthStatus>('unavailable');
  const msgRef = useRef('');

  const prev = prevRef.current;

  if (prev !== status) {
    // Only announce meaningful transitions
    if (status === 'unhealthy' || status === 'unavailable') {
      msgRef.current = 'System health degraded. Check System Health for details.';
    } else if ((prev === 'unhealthy' || prev === 'degraded') && status === 'healthy') {
      msgRef.current = 'System health restored.';
    } else if (status === 'degraded' && prev === 'healthy') {
      msgRef.current = 'System health degraded.';
    } else {
      msgRef.current = '';
    }
    prevRef.current = status;
  }

  return (
    <AccessibilityLiveRegion
      id="health-status-announcer"
      message={msgRef.current}
    />
  );
}
