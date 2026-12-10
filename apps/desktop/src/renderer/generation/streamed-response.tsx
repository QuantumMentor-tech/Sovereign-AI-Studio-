import { useEffect, useRef, useState, type ReactElement } from 'react';
import { Alert, Button, Stack } from '@sovereign/design-system';
import type { ActiveGenerationView, StreamConnectionState } from './generation-reducer.js';
import { GenerationStreamStatus } from './generation-stream-status.js';
import { GenerationMetrics } from './generation-metrics.js';
import { StopGenerationControl } from './stop-generation-control.js';

export interface StreamedResponseProps {
  readonly view: ActiveGenerationView;
  readonly connectionState: StreamConnectionState;
  readonly onStop: () => void;
  readonly onRefresh: () => void;
  readonly onRetry?: () => void;
}

export function StreamedResponse({
  view,
  connectionState,
  onStop,
  onRefresh,
  onRetry,
}: StreamedResponseProps): ReactElement {
  const outputRef = useRef<HTMLDivElement | null>(null);
  const nearBottomRef = useRef(true);
  const [copied, setCopied] = useState(false);

  const handleScroll = () => {
    const el = outputRef.current;
    if (!el) return;
    const distanceFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight;
    nearBottomRef.current = distanceFromBottom <= 48;
  };

  useEffect(() => {
    const el = outputRef.current;
    if (!el || !nearBottomRef.current) return;
    el.scrollTop = el.scrollHeight;
  }, [view.temporaryText]);

  const handleCopy = async () => {
    if (!view.temporaryText || !navigator.clipboard?.writeText) return;
    await navigator.clipboard.writeText(view.temporaryText);
    setCopied(true);
  };

  return (
    <div className="sov-stream-panel" data-testid="streamed-response-panel">
      <Stack gap={2}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 'var(--sov-space-2)' }}>
          <GenerationStreamStatus view={view} connectionState={connectionState} />
          <div style={{ display: 'flex', gap: 'var(--sov-space-2)' }}>
            <StopGenerationControl state={view.state} onStop={onStop} />
            <Button variant="ghost" size="sm" onClick={onRefresh}>
              Manual Refresh
            </Button>
            {view.notSaved && view.temporaryText && (
              <Button variant="ghost" size="sm" onClick={() => void handleCopy()}>
                {copied ? 'Copied' : 'Copy Partial Output'}
              </Button>
            )}
            {(view.state === 'failed' || view.state === 'timed-out') && onRetry && (
              <Button variant="primary" size="sm" onClick={onRetry}>
                Retry
              </Button>
            )}
          </div>
        </div>

        {view.safeError && (
          <Alert intent="warning">{view.safeError}</Alert>
        )}

        {view.temporaryText && (
          <div
            ref={outputRef}
            className="sov-stream-output"
            onScroll={handleScroll}
            aria-label="Streamed assistant output"
          >
            {view.temporaryText}
          </div>
        )}

        <GenerationMetrics view={view} />
      </Stack>
    </div>
  );
}
