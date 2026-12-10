import type { ReactElement } from 'react';
import { Button } from '@sovereign/design-system';
import type { GenerationState } from '../../shared/generation-contracts.js';

export interface StopGenerationControlProps {
  readonly state: GenerationState;
  readonly onStop: () => void;
}

export function StopGenerationControl({ state, onStop }: StopGenerationControlProps): ReactElement | null {
  const isActive = state === 'queued' || state === 'preparing' || state === 'streaming' || state === 'cancelling';
  if (!isActive) return null;

  const isCancelling = state === 'cancelling';
  return (
    <Button
      variant="ghost"
      size="sm"
      disabled={isCancelling}
      aria-label="Stop Generation"
      onClick={onStop}
    >
      {isCancelling ? 'Cancelling…' : 'Stop Generation'}
    </Button>
  );
}
