/**
 * Registry archive/restore control — Step 28.
 */
import { useState, type ReactElement } from 'react';
import { Button, Alert } from '@sovereign/design-system';
import type { RegistryEntityKind } from '../../shared/registry-contracts.js';

interface RegistryArchiveControlProps {
  readonly kind: RegistryEntityKind;
  readonly item: Record<string, unknown>;
  readonly onDone?: () => void;
}

export function RegistryArchiveControl({ kind, item, onDone }: RegistryArchiveControlProps): ReactElement {
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isWorking, setIsWorking] = useState(false);
  const idKey = kind === 'model' ? 'model_id' : kind === 'dataset' ? 'dataset_id' : 'artifact_id';
  const id = item[idKey] as string;
  const status = item['status'] as string;
  const revision = item['revision'] as number;

  const handleArchive = async () => {
    setIsWorking(true); setError(null);
    try {
      const r = await window.sovereign?.registry?.changeStatus(kind, id, 'archive', revision) as any;
      if (r?.conflict) { setError('Record changed. Reload and try again.'); return; }
      setConfirming(false); onDone?.();
    } catch { setError('Could not archive. Backend may be unavailable.'); }
    finally { setIsWorking(false); }
  };

  const handleRestore = async () => {
    setIsWorking(true); setError(null);
    try {
      const r = await window.sovereign?.registry?.changeStatus(kind, id, 'restore', revision) as any;
      if (r?.conflict) { setError('Record changed. Reload and try again.'); return; }
      onDone?.();
    } catch { setError('Could not restore. Backend may be unavailable.'); }
    finally { setIsWorking(false); }
  };

  if (status === 'archived') {
    return (
      <div>
        {error && <Alert intent="warning" aria-live="polite">{error}</Alert>}
        <Button variant="ghost" size="sm" onClick={() => { void handleRestore(); }} disabled={isWorking}>Restore</Button>
        <p style={{ margin: 'var(--sov-space-1) 0 0', fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>Archiving does not delete the file or the record.</p>
      </div>
    );
  }

  if (!confirming) {
    return <Button variant="ghost" size="sm" onClick={() => setConfirming(true)}>Archive</Button>;
  }

  return (
    <div role="alertdialog" aria-labelledby="registry-archive-confirm">
      <p id="registry-archive-confirm" style={{ margin: '0 0 var(--sov-space-2)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-primary)' }}>
        Archive this {kind}?
      </p>
      {error && <Alert intent="warning" aria-live="polite">{error}</Alert>}
      <p style={{ margin: '0 0 var(--sov-space-2)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
        Archiving does not delete the file or the record. The file is not modified. Restoration remains possible.
      </p>
      <div style={{ display: 'flex', gap: 'var(--sov-space-3)' }}>
        <Button variant="primary" size="sm" onClick={() => { void handleArchive(); }} disabled={isWorking} aria-busy={isWorking ? 'true' : undefined}>
          {isWorking ? 'Archiving…' : 'Confirm Archive'}
        </Button>
        <Button variant="ghost" size="sm" onClick={() => { setConfirming(false); setError(null); }} disabled={isWorking}>Cancel</Button>
      </div>
    </div>
  );
}
