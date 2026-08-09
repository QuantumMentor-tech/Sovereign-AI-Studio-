/**
 * Registry create form — Step 28. Metadata-only or local-file.
 * Never displays or stores the source path.
 */
import { useState, type ReactElement } from 'react';
import { Stack, Button, Alert } from '@sovereign/design-system';
import type {
  RegistryEntityKind, RegistrySourceMode,
  ModelFormat, DatasetFormat, ArtifactType, SourceSelectionResult,
} from '../../shared/registry-contracts.js';
import { SourceSelector } from './source-selector.js';

interface RegistryFormProps {
  readonly kind: RegistryEntityKind;
  readonly projectId: string;
  readonly onCreated?: () => void;
  readonly onCancel?: () => void;
}

const MODEL_FORMATS: ModelFormat[] = ['gguf', 'safetensors', 'pytorch', 'onnx', 'other'];
const DATASET_FORMATS: DatasetFormat[] = ['jsonl', 'json', 'csv', 'parquet', 'text', 'other'];
const ARTIFACT_TYPES: ArtifactType[] = ['document', 'image', 'archive', 'configuration', 'report', 'other'];

export function RegistryForm({ kind, projectId, onCreated, onCancel }: RegistryFormProps): ReactElement {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [sourceMode, setSourceMode] = useState<RegistrySourceMode>('metadata-only');
  const [selectedFile, setSelectedFile] = useState<SourceSelectionResult | null>(null);
  const [modelFormat, setModelFormat] = useState<ModelFormat>('gguf');
  const [datasetFormat, setDatasetFormat] = useState<DatasetFormat>('jsonl');
  const [artifactType, setArtifactType] = useState<ArtifactType>('document');
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  const handleSubmit = async () => {
    setError(null);
    if (!name.trim()) { setError('Name is required.'); return; }
    if (sourceMode === 'local-file' && !selectedFile) { setError('Please select a file.'); return; }
    if (sourceMode === 'local-file' && selectedFile && new Date(selectedFile.expires_at) < new Date()) {
      setError('File selection expired. Please select the file again.'); return;
    }
    setIsSaving(true);
    try {
      const base = {
        project_id: projectId,
        name: name.trim(),
        description: description.trim() || null,
        source_mode: sourceMode,
        selection_token: selectedFile?.selection_token ?? null,
      };
      const body =
        kind === 'model'
          ? { ...base, model_format: modelFormat }
          : kind === 'dataset'
          ? { ...base, dataset_format: datasetFormat }
          : { ...base, artifact_type: artifactType };

      await window.sovereign?.registry?.create(kind, body);
      setSavedMsg(`${kind} registered.`);
      onCreated?.();
      setName(''); setDescription(''); setSelectedFile(null);
    } catch {
      setError('Could not create registry record. Backend may be unavailable.');
    } finally { setIsSaving(false); }
  };

  return (
    <section aria-labelledby="registry-form-heading">
      <h4 id="registry-form-heading" style={{ margin: '0 0 var(--sov-space-3)', fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}>
        Register {kind}
      </h4>
      {error && <Alert intent="warning" aria-live="polite">{error}</Alert>}
      {savedMsg && <Alert intent="success" aria-live="polite">{savedMsg}</Alert>}
      <Stack gap={3} style={{ marginTop: 'var(--sov-space-2)' }}>
        <div>
          <label htmlFor="reg-name" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
            Name <span aria-hidden="true">*</span>
          </label>
          <input id="reg-name" type="text" value={name} onChange={e => setName(e.target.value)} maxLength={160} required disabled={isSaving}
            style={{ width: '100%', padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-300)', boxSizing: 'border-box' }} />
        </div>

        {kind === 'model' && (
          <div>
            <label htmlFor="model-format" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>Format</label>
            <select id="model-format" value={modelFormat} onChange={e => setModelFormat(e.target.value as ModelFormat)} disabled={isSaving}
              style={{ padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-200)' }}>
              {MODEL_FORMATS.map(f => <option key={f} value={f}>{f}</option>)}
            </select>
          </div>
        )}

        {kind === 'dataset' && (
          <div>
            <label htmlFor="dataset-format" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>Format</label>
            <select id="dataset-format" value={datasetFormat} onChange={e => setDatasetFormat(e.target.value as DatasetFormat)} disabled={isSaving}
              style={{ padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-200)' }}>
              {DATASET_FORMATS.map(f => <option key={f} value={f}>{f}</option>)}
            </select>
          </div>
        )}

        {kind === 'artifact' && (
          <div>
            <label htmlFor="artifact-type" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>Artifact Type</label>
            <select id="artifact-type" value={artifactType} onChange={e => setArtifactType(e.target.value as ArtifactType)} disabled={isSaving}
              style={{ padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-200)' }}>
              {ARTIFACT_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
        )}

        <div>
          <label style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>Source</label>
          <div style={{ display: 'flex', gap: 'var(--sov-space-3)' }}>
            <label style={{ display: 'flex', alignItems: 'center', gap: 'var(--sov-space-2)', cursor: 'pointer', fontSize: 'var(--sov-font-size-200)' }}>
              <input type="radio" value="metadata-only" checked={sourceMode === 'metadata-only'} onChange={() => setSourceMode('metadata-only')} disabled={isSaving} />
              Metadata only
            </label>
            <label style={{ display: 'flex', alignItems: 'center', gap: 'var(--sov-space-2)', cursor: 'pointer', fontSize: 'var(--sov-font-size-200)' }}>
              <input type="radio" value="local-file" checked={sourceMode === 'local-file'} onChange={() => setSourceMode('local-file')} disabled={isSaving} />
              Local file
            </label>
          </div>
        </div>

        {sourceMode === 'local-file' && (
          <SourceSelector kind={kind} onSelected={setSelectedFile} disabled={isSaving} />
        )}

        <div style={{ display: 'flex', gap: 'var(--sov-space-3)' }}>
          <Button variant="primary" size="sm" onClick={() => { void handleSubmit(); }} disabled={isSaving} aria-busy={isSaving ? 'true' : undefined}>
            {isSaving ? 'Registering…' : 'Register'}
          </Button>
          {onCancel && <Button variant="ghost" size="sm" onClick={onCancel} disabled={isSaving}>Cancel</Button>}
        </div>
      </Stack>
    </section>
  );
}
