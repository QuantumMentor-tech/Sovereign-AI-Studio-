import type { ReactElement } from 'react';
import type { ActiveGenerationView } from './generation-reducer.js';

export interface GenerationMetricsProps {
  readonly view: ActiveGenerationView;
}

export function GenerationMetrics({ view }: GenerationMetricsProps): ReactElement | null {
  const hasAny =
    view.timeToFirstTokenMs !== null ||
    view.generatedTokenCount !== null ||
    view.tokensPerSecond !== null ||
    view.durationMs !== null ||
    view.finishReason !== null;

  if (!hasAny) return null;

  return (
    <div className="sov-stream-metrics" aria-label="Runtime-reported generation metrics">
      {view.timeToFirstTokenMs !== null && (
        <span>TTFT (reported): {view.timeToFirstTokenMs} ms</span>
      )}
      {view.generatedTokenCount !== null && (
        <span>Tokens (estimated): {view.generatedTokenCount}</span>
      )}
      {view.tokensPerSecond !== null && (
        <span>Throughput (estimated): {view.tokensPerSecond} tok/s</span>
      )}
      {view.durationMs !== null && (
        <span>Duration: {view.durationMs} ms</span>
      )}
      {view.finishReason !== null && (
        <span>Finish: {view.finishReason}</span>
      )}
    </div>
  );
}
