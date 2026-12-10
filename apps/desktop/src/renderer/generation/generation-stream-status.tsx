import type { ReactElement } from 'react';
import { Badge } from '@sovereign/design-system';
import type { ActiveGenerationView, StreamConnectionState } from './generation-reducer.js';

const STATE_LABELS: Record<ActiveGenerationView['state'], string> = {
  queued: 'Queued',
  preparing: 'Preparing',
  streaming: 'Generating',
  cancelling: 'Cancelling',
  completed: 'Completed',
  cancelled: 'Cancelled',
  failed: 'Failed',
  'timed-out': 'Timed out',
};

export interface GenerationStreamStatusProps {
  readonly view: ActiveGenerationView;
  readonly connectionState: StreamConnectionState;
}

export function GenerationStreamStatus({
  view,
  connectionState,
}: GenerationStreamStatusProps): ReactElement {
  const connLabel =
    connectionState === 'reconnecting'
      ? 'Reconnecting'
      : connectionState === 'reconciling'
        ? 'Fallback reconciliation'
        : connectionState === 'interrupted'
          ? 'Interrupted'
          : null;

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--sov-space-2)', alignItems: 'center' }} data-testid="generation-stream-status">
      <Badge>{STATE_LABELS[view.state]}</Badge>
      {connLabel && <Badge>{connLabel}</Badge>}
      {view.notSaved && <Badge>Not saved</Badge>}
    </div>
  );
}
