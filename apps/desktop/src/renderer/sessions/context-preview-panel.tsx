import type { ReactElement } from 'react';
import { Alert, Badge, Button, Card, Stack } from '@sovereign/design-system';
import type { ContextPlanResult } from '../../shared/session-contracts.js';

export interface ContextPreviewPanelProps {
  readonly preview: ContextPlanResult | null;
  readonly onRefreshPreview: () => void;
  readonly isBusy: boolean;
}

export function ContextPreviewPanel({
  preview,
  onRefreshPreview,
  isBusy,
}: ContextPreviewPanelProps): ReactElement {
  return (
    <Card>
      <Stack gap={2}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 'var(--sov-space-2)' }}>
          <strong>Context Preview</strong>
          <Button variant="ghost" size="sm" onClick={onRefreshPreview} disabled={isBusy}>
            Preview Context
          </Button>
        </div>

        {!preview ? (
          <p style={{ margin: 0, fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
            Run Preview Context to inspect effective context size, included/excluded messages, and token budget without modifying the session.
          </p>
        ) : (
          <Stack gap={2}>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--sov-space-2)' }}>
              <Badge>Effective limit: {preview.effective_context_limit} tokens</Badge>
              <Badge>Estimated input: {preview.estimated_input_tokens} tokens</Badge>
              <Badge>Reserved output: {preview.reserved_generation_tokens} tokens</Badge>
              <Badge>Remaining: {preview.remaining_tokens} tokens</Badge>
              <Badge>Confidence: {preview.estimation_confidence}</Badge>
            </div>
            <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
              Included messages: {preview.included_message_ids.length} | Excluded messages: {preview.excluded_message_ids.length}
              {preview.truncation_required ? ' (truncation active)' : ''}
            </div>
            {preview.warnings.length > 0 && (
              <Alert intent="warning">
                <ul style={{ margin: 0, paddingLeft: '1.25rem' }}>
                  {preview.warnings.map((w, idx) => (
                    <li key={idx}>{w}</li>
                  ))}
                </ul>
              </Alert>
            )}
          </Stack>
        )}
      </Stack>
    </Card>
  );
}
