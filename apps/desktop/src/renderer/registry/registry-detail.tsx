/**
 * Registry record detail — Step 28. No source paths displayed.
 */
import type { ReactElement } from 'react';
import { Card, Stack, Button } from '@sovereign/design-system';
import type { RegistryEntityKind } from '../../shared/registry-contracts.js';
import { AvailabilityBadge } from './availability-badge.js';
import { RegistryArchiveControl } from './archive-control.js';
import { ModelQuantizationPanel } from './model-quantization-panel.js';
import { ModelProfilesPanel } from './model-profiles-panel.js';
import { ModelBenchmarkingPanel } from '../benchmarking/index.js';

interface RegistryDetailProps {
  readonly kind: RegistryEntityKind;
  readonly item: Record<string, unknown>;
  readonly onRefreshed?: () => void;
  readonly onArchived?: () => void;
}

export function RegistryDetail({ kind, item, onRefreshed, onArchived }: RegistryDetailProps): ReactElement {
  const idKey = kind === 'model' ? 'model_id' : kind === 'dataset' ? 'dataset_id' : 'artifact_id';
  const id = item[idKey] as string;
  const name = item['name'] as string;
  const avail = item['availability_state'] as string;
  const status = item['status'] as string;
  const sourceName = item['source_name'] as string | null;
  const sizeBytes = item['size_bytes'] as number | null;
  const sourceMode = item['source_mode'] as string;
  const projectId = item['project_id'] as string;

  const handleRefresh = async () => {
    await window.sovereign?.registry?.refresh(kind, id);
    onRefreshed?.();
  };

  return (
    <Stack gap={5}>
    <Card variant="outlined" padding="md">
      <Card.Header>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}>
            {name}
            {status === 'archived' && (
              <span style={{ marginLeft: 'var(--sov-space-3)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)', fontWeight: 'normal' }}>(Archived)</span>
            )}
          </h3>
          <AvailabilityBadge state={avail as any} />
        </div>
      </Card.Header>
      <Card.Body>
        <Stack gap={2}>
          <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
            Source mode: {sourceMode}
          </div>
          {sourceName && (
            <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
              File: {sourceName}
              {sizeBytes !== null && ` (${Math.round(sizeBytes / 1024)} KB)`}
            </div>
          )}
          <p style={{ margin: 0, fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
            No files are copied, moved, or executed. This is a metadata record only.
          </p>
          <div style={{ display: 'flex', gap: 'var(--sov-space-3)' }}>
            {sourceMode === 'local-file' && (
              <Button variant="ghost" size="sm" onClick={() => { void handleRefresh(); }}>
                Refresh Availability
              </Button>
            )}
            <RegistryArchiveControl
              kind={kind}
              item={item}
              {...(onArchived !== undefined ? { onDone: onArchived } : {})}
            />
          </div>
        </Stack>
      </Card.Body>
    </Card>
    {kind === 'model' && <ModelQuantizationPanel modelId={id} projectId={projectId} />}
    {kind === 'model' && <ModelProfilesPanel modelId={id} />}
    {kind === 'model' && <ModelBenchmarkingPanel modelId={id} />}
    </Stack>
  );
}
