/**
 * Workspace create/edit form — Step 27. No filesystem.
 */
import { useState, type ReactElement } from 'react';
import { Stack, Button, Alert } from '@sovereign/design-system';
import type { WorkspaceType } from '../../shared/workspace-contracts.js';
import { WORKSPACE_TYPES } from '../../shared/workspace-contracts.js';

interface WorkspaceFormProps {
  readonly projectId: string;
  readonly onCreated?: (workspaceId: string) => void;
  readonly onCancel?: () => void;
}

export function WorkspaceForm({ projectId, onCreated, onCancel }: WorkspaceFormProps): ReactElement {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [wsType, setWsType] = useState<WorkspaceType>('general');
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  const handleSubmit = async () => {
    setError(null);
    if (!name.trim()) { setError('Name is required.'); return; }
    if (name.length > 120) { setError('Name must be at most 120 characters.'); return; }
    setIsSaving(true);
    try {
      const result = await window.sovereign?.workspaces?.create(projectId, {
        name: name.trim(),
        description: description.trim() || null,
        workspace_type: wsType,
      });
      if (result?.conflict) { setError('A workspace with this name already exists in this project.'); return; }
      if (result?.snapshot) {
        setSavedMsg('Workspace created.');
        onCreated?.(result.snapshot.workspace_id);
        setName('');
        setDescription('');
        setWsType('general');
      }
    } catch { setError('Could not create workspace. Backend may be unavailable.'); }
    finally { setIsSaving(false); }
  };

  return (
    <section aria-labelledby="workspace-form-heading">
      <h4 id="workspace-form-heading" style={{ margin: '0 0 var(--sov-space-3)', fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}>
        Create Workspace
      </h4>
      {error && <Alert intent="warning" aria-live="polite">{error}</Alert>}
      {savedMsg && <Alert intent="success" aria-live="polite">{savedMsg}</Alert>}
      <Stack gap={3} style={{ marginTop: 'var(--sov-space-2)' }}>
        <div>
          <label htmlFor="ws-name" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
            Workspace Name <span aria-hidden="true">*</span>
          </label>
          <input
            id="ws-name"
            type="text"
            value={name}
            onChange={e => setName(e.target.value)}
            maxLength={120}
            required
            disabled={isSaving}
            aria-required="true"
            style={{ width: '100%', padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-300)', boxSizing: 'border-box' }}
          />
        </div>
        <div>
          <label htmlFor="ws-type" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
            Workspace Type
          </label>
          <select
            id="ws-type"
            value={wsType}
            onChange={e => setWsType(e.target.value as WorkspaceType)}
            disabled={isSaving}
            style={{ padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-200)' }}
          >
            {WORKSPACE_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
          </select>
          <p style={{ margin: 'var(--sov-space-1) 0 0', fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
            Type is descriptive only. No directories or repositories are created.
          </p>
        </div>
        <div>
          <label htmlFor="ws-desc" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
            Description
          </label>
          <textarea
            id="ws-desc"
            value={description}
            onChange={e => setDescription(e.target.value)}
            maxLength={2000}
            disabled={isSaving}
            rows={2}
            style={{ width: '100%', padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-200)', boxSizing: 'border-box', resize: 'vertical' }}
          />
        </div>
        <div style={{ display: 'flex', gap: 'var(--sov-space-3)' }}>
          <Button variant="primary" size="sm" onClick={() => { void handleSubmit(); }} disabled={isSaving} aria-busy={isSaving ? 'true' : undefined}>
            {isSaving ? 'Creating…' : 'Create Workspace'}
          </Button>
          {onCancel && <Button variant="ghost" size="sm" onClick={onCancel} disabled={isSaving}>Cancel</Button>}
        </div>
      </Stack>
    </section>
  );
}
