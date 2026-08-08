/**
 * Project create/edit form — Step 27. Accessible. No filesystem.
 */
import { useState, type ReactElement } from 'react';
import { Stack, Button, Alert } from '@sovereign/design-system';

interface ProjectFormProps {
  readonly onCreated?: (projectId: string) => void;
  readonly onCancel?: () => void;
}

export function ProjectForm({ onCreated, onCancel }: ProjectFormProps): ReactElement {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  const handleSubmit = async () => {
    setError(null);
    if (!name.trim()) { setError('Name is required.'); return; }
    if (name.length > 120) { setError('Name must be at most 120 characters.'); return; }
    setIsSaving(true);
    try {
      const result = await window.sovereign?.projects?.create({
        name: name.trim(),
        description: description.trim() || null,
      });
      if (result?.conflict) { setError('A project with this name already exists.'); return; }
      if (result?.snapshot) {
        setSavedMsg('Project created.');
        onCreated?.(result.snapshot.project_id);
        setName('');
        setDescription('');
      }
    } catch { setError('Could not create project. Backend may be unavailable.'); }
    finally { setIsSaving(false); }
  };

  return (
    <section aria-labelledby="project-form-heading">
      <h4 id="project-form-heading" style={{ margin: '0 0 var(--sov-space-3)', fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}>
        Create Project
      </h4>
      {error && <Alert intent="warning" aria-live="polite">{error}</Alert>}
      {savedMsg && <Alert intent="success" aria-live="polite">{savedMsg}</Alert>}
      <Stack gap={3} style={{ marginTop: 'var(--sov-space-2)' }}>
        <div>
          <label htmlFor="project-name" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
            Project Name <span aria-hidden="true">*</span>
          </label>
          <input
            id="project-name"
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
          <label htmlFor="project-desc" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
            Description
          </label>
          <textarea
            id="project-desc"
            value={description}
            onChange={e => setDescription(e.target.value)}
            maxLength={2000}
            disabled={isSaving}
            rows={3}
            style={{ width: '100%', padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-200)', boxSizing: 'border-box', resize: 'vertical' }}
          />
        </div>
        <div style={{ display: 'flex', gap: 'var(--sov-space-3)' }}>
          <Button variant="primary" size="sm" onClick={() => { void handleSubmit(); }} disabled={isSaving} aria-busy={isSaving ? 'true' : undefined}>
            {isSaving ? 'Creating…' : 'Create Project'}
          </Button>
          {onCancel && <Button variant="ghost" size="sm" onClick={onCancel} disabled={isSaving}>Cancel</Button>}
        </div>
      </Stack>
    </section>
  );
}
