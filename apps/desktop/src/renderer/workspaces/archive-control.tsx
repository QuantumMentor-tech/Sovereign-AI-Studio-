/**
 * Archive/restore control — Step 27.
 * Accessible confirmation. No deletion. Explains consequences.
 */
import { useState, type ReactElement } from 'react';
import { Button, Alert } from '@sovereign/design-system';

interface ArchiveControlProps {
  readonly type: 'project' | 'workspace';
  readonly name: string;
  readonly status: 'active' | 'archived';
  readonly revision: number;
  readonly id: string;
  readonly projectId?: string; // for workspace archive only
  readonly onDone?: () => void;
}

export function ArchiveControl({ type, name, status, revision, id, onDone }: ArchiveControlProps): ReactElement {
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isWorking, setIsWorking] = useState(false);

  const handleArchive = async () => {
    setError(null);
    setIsWorking(true);
    try {
      let result: { snapshot: unknown; conflict: boolean } | undefined;
      if (type === 'project') {
        result = await window.sovereign?.projects?.archive(id, revision);
      } else {
        result = await window.sovereign?.workspaces?.archive(id, revision);
      }
      if (result?.conflict) {
        setError('Record was changed. Please reload and try again.');
        return;
      }
      setConfirming(false);
      onDone?.();
    } catch {
      setError('Could not archive. Backend may be unavailable.');
    } finally {
      setIsWorking(false);
    }
  };

  const handleRestore = async () => {
    setError(null);
    setIsWorking(true);
    try {
      let result: { snapshot: unknown; conflict: boolean } | undefined;
      if (type === 'project') {
        result = await window.sovereign?.projects?.restore(id, revision);
      } else {
        result = await window.sovereign?.workspaces?.restore(id, revision);
      }
      if (result?.conflict) {
        setError('Record was changed. Please reload and try again.');
        return;
      }
      onDone?.();
    } catch {
      setError('Could not restore. Backend may be unavailable.');
    } finally {
      setIsWorking(false);
    }
  };

  if (status === 'archived') {
    return (
      <div>
        {error && <Alert intent="warning" aria-live="polite">{error}</Alert>}
        <Button variant="ghost" size="sm" onClick={() => { void handleRestore(); }} disabled={isWorking}>
          {isWorking ? 'Restoring…' : 'Restore'}
        </Button>
        <p style={{ margin: 'var(--sov-space-1) 0 0', fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
          Restoring does not create directories or execute commands.
        </p>
      </div>
    );
  }

  if (!confirming) {
    return (
      <Button variant="ghost" size="sm" onClick={() => setConfirming(true)}>
        Archive
      </Button>
    );
  }

  return (
    <div role="alertdialog" aria-labelledby="archive-confirm-heading" aria-modal="false">
      <h5 id="archive-confirm-heading" style={{ margin: '0 0 var(--sov-space-2)', fontSize: 'var(--sov-font-size-200)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}>
        Archive {type === 'project' ? 'Project' : 'Workspace'}: {name}?
      </h5>
      {error && <Alert intent="warning" aria-live="polite">{error}</Alert>}
      <ul style={{ margin: '0 0 var(--sov-space-3)', paddingLeft: 'var(--sov-space-4)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
        <li>Archiving does not delete data.</li>
        {type === 'project' && <li>All active workspaces in this project will also be archived.</li>}
        <li>Active selection may be cleared.</li>
        <li>Restoration remains possible at any time.</li>
      </ul>
      <div style={{ display: 'flex', gap: 'var(--sov-space-3)' }}>
        <Button variant="primary" size="sm" onClick={() => { void handleArchive(); }} disabled={isWorking} aria-busy={isWorking ? 'true' : undefined}>
          {isWorking ? 'Archiving…' : 'Confirm Archive'}
        </Button>
        <Button variant="ghost" size="sm" onClick={() => { setConfirming(false); setError(null); }} disabled={isWorking}>
          Cancel
        </Button>
      </div>
    </div>
  );
}
