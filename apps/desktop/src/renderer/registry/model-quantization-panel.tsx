/** Model quantization and family metadata — Step 34. No source paths displayed. */
import { useCallback, useEffect, useState, type ReactElement } from 'react';
import {
  Alert,
  Button,
  FormField,
  Select,
  Spinner,
  Stack,
  StatusBadge,
  TextInput,
} from '@sovereign/design-system';
import type {
  ModelFamily,
  ModelProfileBridgeError,
  ModelProfileBridgeResult,
  ModelVariant,
} from '../../shared/model-profile-contracts.js';

interface ModelQuantizationPanelProps {
  readonly modelId: string;
  readonly projectId: string;
}

function isBridgeError<T extends object>(result: ModelProfileBridgeResult<T>): result is ModelProfileBridgeError {
  return 'error' in result;
}

export function ModelQuantizationPanel({ modelId, projectId }: ModelQuantizationPanelProps): ReactElement {
  const [variant, setVariant] = useState<ModelVariant | null>(null);
  const [families, setFamilies] = useState<ModelFamily[]>([]);
  const [quantization, setQuantization] = useState('');
  const [familyId, setFamilyId] = useState('');
  const [newFamilyName, setNewFamilyName] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const load = useCallback(async () => {
    const bridge = window.sovereign?.modelProfiles;
    if (!bridge) {
      setError('Model profile management is unavailable.');
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError(null);
    try {
      const [variantResult, familiesResult] = await Promise.all([
        bridge.getVariant(modelId),
        bridge.listFamilies(projectId),
      ]);
      if (isBridgeError(variantResult)) {
        setError(variantResult.error);
        return;
      }
      if (isBridgeError(familiesResult)) {
        setError(familiesResult.error);
        return;
      }
      setVariant(variantResult);
      setQuantization(variantResult.quantization_original_label ?? variantResult.quantization);
      setFamilyId(variantResult.family_id ?? '');
      setFamilies(familiesResult);
    } catch {
      setError('Could not load quantization metadata.');
    } finally {
      setIsLoading(false);
    }
  }, [modelId, projectId]);

  useEffect(() => {
    void load();
  }, [load]);

  const handleSave = async () => {
    const bridge = window.sovereign?.modelProfiles;
    if (!bridge || !quantization.trim()) return;
    setIsSaving(true);
    setError(null);
    setNotice(null);
    try {
      const result = await bridge.updateVariant(modelId, {
        quantization: quantization.trim(),
        family_id: familyId || null,
      });
      if (isBridgeError(result)) {
        setError(result.error);
      } else {
        setVariant(result);
        setNotice('Quantization metadata saved.');
      }
    } catch {
      setError('Could not save quantization metadata.');
    } finally {
      setIsSaving(false);
    }
  };

  const handleCreateFamily = async () => {
    const bridge = window.sovereign?.modelProfiles;
    if (!bridge || !newFamilyName.trim()) return;
    setIsSaving(true);
    setError(null);
    setNotice(null);
    try {
      const result = await bridge.createFamily({ project_id: projectId, name: newFamilyName.trim() });
      if (isBridgeError(result)) {
        setError(result.error);
      } else {
        setFamilies(current => [...current, result].sort((left, right) => left.name.localeCompare(right.name)));
        setFamilyId(result.family_id);
        setNewFamilyName('');
        setNotice('Family created. Save metadata to assign this model.');
      }
    } catch {
      setError('Could not create the model family.');
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <section aria-labelledby={`quantization-heading-${modelId}`} style={{ borderTop: '1px solid var(--sov-color-border-subtle)', paddingTop: 'var(--sov-space-5)' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 'var(--sov-space-3)', flexWrap: 'wrap' }}>
        <h3 id={`quantization-heading-${modelId}`} style={{ margin: 0, fontSize: 'var(--sov-font-size-400)', color: 'var(--sov-color-text-primary)' }}>
          Quantization
        </h3>
        {variant && <StatusBadge intent={variant.quantization_confidence === 'verified' ? 'success' : variant.quantization_confidence === 'unknown' ? 'warning' : 'available'} label={`${variant.quantization_confidence} confidence`} />}
      </div>

      {isLoading ? (
        <div style={{ padding: 'var(--sov-space-4) 0' }}><Spinner size="sm" label="Loading quantization metadata" /></div>
      ) : (
        <Stack gap={3} style={{ marginTop: 'var(--sov-space-3)' }}>
          {error && <Alert intent="danger">{error}</Alert>}
          {notice && <Alert intent="success">{notice}</Alert>}
          {variant && (
            <p style={{ margin: 0, color: 'var(--sov-color-text-secondary)', fontSize: 'var(--sov-font-size-200)' }}>
              Stored value: <strong>{variant.quantization}</strong>
              {variant.quantization_original_label && `; reported label: ${variant.quantization_original_label}`}
            </p>
          )}
          <div className="model-profile-form-grid">
            <FormField label="Quantization label" required description="Preserves the exact label you report.">
              <TextInput value={quantization} onChange={event => setQuantization(event.target.value)} maxLength={100} disabled={isSaving} />
            </FormField>
            <FormField label="Model family" description="Groups related model variants.">
              <Select
                value={familyId}
                onChange={event => setFamilyId(event.target.value)}
                disabled={isSaving}
                options={[{ value: '', label: 'No family' }, ...families.map(family => ({ value: family.family_id, label: family.name }))]}
              />
            </FormField>
          </div>
          <Button variant="primary" size="sm" onClick={() => { void handleSave(); }} disabled={isSaving || !quantization.trim()}>
            {isSaving ? 'Saving…' : 'Save Metadata'}
          </Button>

          <div style={{ borderTop: '1px solid var(--sov-color-border-subtle)', paddingTop: 'var(--sov-space-3)' }}>
            <FormField label="New family name" description="Creates a project-scoped family.">
              <TextInput value={newFamilyName} onChange={event => setNewFamilyName(event.target.value)} maxLength={100} disabled={isSaving} />
            </FormField>
            <div style={{ marginTop: 'var(--sov-space-2)' }}>
              <Button variant="ghost" size="sm" onClick={() => { void handleCreateFamily(); }} disabled={isSaving || !newFamilyName.trim()}>
                Create Family
              </Button>
            </div>
          </div>
        </Stack>
      )}
    </section>
  );
}