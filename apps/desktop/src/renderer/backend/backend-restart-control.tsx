/**
 * BackendRestartControl — restart backend button.
 * Uses shared Button component. Accessible. No persistence.
 * Never exposes token, host, port, or raw error details.
 */
import { useState, type ReactElement } from 'react';
import { Button, Alert } from '@sovereign/design-system';
import { useBackendStatus } from './backend-context.js';
import type { BackendRendererStatus } from '../../shared/backend-contracts.js';

const BUSY_STATUSES = new Set<BackendRendererStatus>(['starting', 'restarting', 'stopping'] as BackendRendererStatus[]);

export function BackendRestartControl(): ReactElement {
  const { status, isRestartPending, restart } = useBackendStatus();
  const [lastMessage, setLastMessage] = useState<string | null>(null);
  const [lastSuccess, setLastSuccess] = useState<boolean | null>(null);

  const isBusy = isRestartPending || BUSY_STATUSES.has(status.status);
  const canAct = status.canRestart && !isBusy;

  const handleRestart = async (): Promise<void> => {
    if (!canAct) return;
    setLastMessage(null);
    const result = await restart();
    if (result !== null) {
      setLastSuccess(result.success);
      setLastMessage(result.safeMessage);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--sov-space-3)' }}>
      <Button
        variant="secondary"
        size="sm"
        onClick={() => { void handleRestart(); }}
        disabled={!canAct}
        aria-busy={isBusy ? 'true' : undefined}
        aria-label="Restart backend service"
      >
        {isBusy ? 'Restarting…' : 'Restart backend'}
      </Button>
      {lastMessage !== null && (
        <Alert intent={lastSuccess === true ? 'success' : 'warning'}>
          {lastMessage}
        </Alert>
      )}
    </div>
  );
}
