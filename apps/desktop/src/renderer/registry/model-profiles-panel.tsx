/** Runtime profile management — Step 34. No paths, prompts, or generated output. */
import { useCallback, useEffect, useState, type ReactElement } from 'react';
import {
  Alert,
  Button,
  FormField,
  Select,
  Spinner,
  Stack,
  StatusBadge,
  Switch,
  TextArea,
  TextInput,
} from '@sovereign/design-system';
import type {
  ComputeMode,
  MemoryEstimate,
  ModelProfile,
  ModelProfileBridgeError,
  ModelProfileBridgeResult,
  ProfileCompatibilityResult,
  ProfileCreateRequest,
  ProfileRecommendation,
  ProfileUpdateRequest,
} from '../../shared/model-profile-contracts.js';
import { PROFILE_LIMITS } from '../../shared/model-profile-contracts.js';

interface ModelProfilesPanelProps {
  readonly modelId: string;
}

interface ProfileDraft {
  name: string;
  description: string;
  runtimeAdapterId: string;
  computeMode: ComputeMode;
  contextSize: number;
  cpuThreads: number;
  batchSize: number;
  gpuOffloadLayers: number;
  memoryMapEnabled: boolean;
  memoryLockEnabled: boolean;
  executionTimeoutSeconds: number;
}

const EMPTY_DRAFT: ProfileDraft = {
  name: '',
  description: '',
  runtimeAdapterId: 'llama-cpp',
  computeMode: 'automatic',
  contextSize: 4096,
  cpuThreads: 4,
  batchSize: 512,
  gpuOffloadLayers: 0,
  memoryMapEnabled: true,
  memoryLockEnabled: false,
  executionTimeoutSeconds: 120,
};

function isBridgeError<T extends object>(result: ModelProfileBridgeResult<T>): result is ModelProfileBridgeError {
  return 'error' in result;
}

function profileDraft(profile: ModelProfile): ProfileDraft {
  return {
    name: profile.name,
    description: profile.description ?? '',
    runtimeAdapterId: profile.runtime_adapter_id,
    computeMode: profile.compute_mode,
    contextSize: profile.context_size,
    cpuThreads: profile.cpu_threads,
    batchSize: profile.batch_size,
    gpuOffloadLayers: profile.gpu_offload_layers,
    memoryMapEnabled: profile.memory_map_enabled,
    memoryLockEnabled: profile.memory_lock_enabled,
    executionTimeoutSeconds: profile.execution_timeout_seconds,
  };
}

function formatBytes(value: number | null): string {
  if (value === null) return 'Unavailable';
  const gibibytes = value / (1024 ** 3);
  return `${gibibytes.toFixed(gibibytes >= 10 ? 1 : 2)} GiB`;
}

interface ProfileFormProps {
  readonly editing: ModelProfile | null;
  readonly recommendation: ProfileRecommendation | null;
  readonly isSaving: boolean;
  readonly onSubmit: (request: ProfileCreateRequest | ProfileUpdateRequest) => Promise<void>;
  readonly onCancelEdit: () => void;
}

function ProfileForm({ editing, recommendation, isSaving, onSubmit, onCancelEdit }: ProfileFormProps): ReactElement {
  const [draft, setDraft] = useState<ProfileDraft>(editing ? profileDraft(editing) : EMPTY_DRAFT);
  const [validationError, setValidationError] = useState<string | null>(null);

  useEffect(() => {
    setDraft(editing ? profileDraft(editing) : EMPTY_DRAFT);
    setValidationError(null);
  }, [editing]);

  const update = <K extends keyof ProfileDraft>(key: K, value: ProfileDraft[K]) => {
    setDraft(current => ({ ...current, [key]: value }));
  };

  const applyRecommendation = () => {
    if (!recommendation) return;
    setDraft(current => ({
      ...current,
      computeMode: recommendation.suggested_compute_mode ?? current.computeMode,
      contextSize: recommendation.suggested_context_size ?? current.contextSize,
      cpuThreads: recommendation.suggested_cpu_threads ?? current.cpuThreads,
      batchSize: recommendation.suggested_batch_size ?? current.batchSize,
      gpuOffloadLayers: recommendation.suggested_gpu_offload_layers ?? current.gpuOffloadLayers,
      memoryMapEnabled: recommendation.memory_map_recommended ?? current.memoryMapEnabled,
    }));
  };

  const submit = async () => {
    setValidationError(null);
    if (!draft.name.trim()) { setValidationError('Profile name is required.'); return; }
    if (!draft.runtimeAdapterId.trim()) { setValidationError('Runtime adapter is required.'); return; }
    const numericRules: Array<[number, number, number, string]> = [
      [draft.contextSize, PROFILE_LIMITS.CONTEXT_MIN, PROFILE_LIMITS.CONTEXT_MAX, 'Context size'],
      [draft.cpuThreads, PROFILE_LIMITS.THREADS_MIN, PROFILE_LIMITS.THREADS_MAX, 'CPU threads'],
      [draft.batchSize, PROFILE_LIMITS.BATCH_MIN, PROFILE_LIMITS.BATCH_MAX, 'Batch size'],
      [draft.gpuOffloadLayers, PROFILE_LIMITS.GPU_LAYERS_MIN, PROFILE_LIMITS.GPU_LAYERS_MAX, 'GPU offload layers'],
      [draft.executionTimeoutSeconds, PROFILE_LIMITS.TIMEOUT_MIN, PROFILE_LIMITS.TIMEOUT_MAX, 'Execution timeout'],
    ];
    const invalid = numericRules.find(([value, minimum, maximum]) => !Number.isInteger(value) || value < minimum || value > maximum);
    if (invalid) { setValidationError(`${invalid[3]} must be between ${invalid[1]} and ${invalid[2]}.`); return; }

    const common = {
      name: draft.name.trim(),
      description: draft.description.trim() || null,
      compute_mode: draft.computeMode,
      context_size: draft.contextSize,
      cpu_threads: draft.cpuThreads,
      batch_size: draft.batchSize,
      gpu_offload_layers: draft.gpuOffloadLayers,
      memory_map_enabled: draft.memoryMapEnabled,
      memory_lock_enabled: draft.memoryLockEnabled,
      execution_timeout_seconds: draft.executionTimeoutSeconds,
    };
    if (editing) {
      await onSubmit({ ...common, expected_revision: editing.revision });
    } else {
      await onSubmit({ ...common, runtime_adapter_id: draft.runtimeAdapterId.trim() });
      setDraft(EMPTY_DRAFT);
    }
  };

  return (
    <section aria-labelledby="profile-form-heading" className="model-profile-editor">
      <div className="model-profile-section-heading">
        <h4 id="profile-form-heading">{editing ? `Edit ${editing.name}` : 'Create Profile'}</h4>
        {recommendation && <Button variant="ghost" size="sm" onClick={applyRecommendation} disabled={isSaving}>Use Recommendation</Button>}
      </div>
      {validationError && <Alert intent="danger">{validationError}</Alert>}
      <Stack gap={3}>
        <div className="model-profile-form-grid">
          <FormField label="Profile name" required><TextInput value={draft.name} onChange={event => update('name', event.target.value)} maxLength={PROFILE_LIMITS.NAME_MAX} disabled={isSaving} /></FormField>
          <FormField label="Runtime adapter" required {...(editing ? { description: 'The adapter cannot be changed after creation.' } : {})}>
            <Select value={draft.runtimeAdapterId} onChange={event => update('runtimeAdapterId', event.target.value)} disabled={isSaving || editing !== null} options={[{ value: 'llama-cpp', label: 'llama.cpp' }, { value: 'transformers', label: 'Transformers' }]} />
          </FormField>
          <FormField label="Compute mode"><Select value={draft.computeMode} onChange={event => update('computeMode', event.target.value as ComputeMode)} disabled={isSaving} options={[{ value: 'automatic', label: 'Automatic' }, { value: 'cpu', label: 'CPU' }, { value: 'accelerator-preferred', label: 'Accelerator preferred' }]} /></FormField>
          <FormField label="Context size"><TextInput type="number" value={draft.contextSize} onChange={event => update('contextSize', Number(event.target.value))} min={PROFILE_LIMITS.CONTEXT_MIN} max={PROFILE_LIMITS.CONTEXT_MAX} disabled={isSaving} /></FormField>
          <FormField label="CPU threads"><TextInput type="number" value={draft.cpuThreads} onChange={event => update('cpuThreads', Number(event.target.value))} min={PROFILE_LIMITS.THREADS_MIN} max={PROFILE_LIMITS.THREADS_MAX} disabled={isSaving} /></FormField>
          <FormField label="Batch size"><TextInput type="number" value={draft.batchSize} onChange={event => update('batchSize', Number(event.target.value))} min={PROFILE_LIMITS.BATCH_MIN} max={PROFILE_LIMITS.BATCH_MAX} disabled={isSaving} /></FormField>
          <FormField label="GPU offload layers"><TextInput type="number" value={draft.gpuOffloadLayers} onChange={event => update('gpuOffloadLayers', Number(event.target.value))} min={PROFILE_LIMITS.GPU_LAYERS_MIN} max={PROFILE_LIMITS.GPU_LAYERS_MAX} disabled={isSaving} /></FormField>
          <FormField label="Timeout (seconds)"><TextInput type="number" value={draft.executionTimeoutSeconds} onChange={event => update('executionTimeoutSeconds', Number(event.target.value))} min={PROFILE_LIMITS.TIMEOUT_MIN} max={PROFILE_LIMITS.TIMEOUT_MAX} disabled={isSaving} /></FormField>
        </div>
        <FormField label="Description"><TextArea value={draft.description} onChange={event => update('description', event.target.value)} maxLength={PROFILE_LIMITS.DESC_MAX} rows={3} disabled={isSaving} /></FormField>
        <div className="model-profile-switches">
          <Switch label="Memory mapping" checked={draft.memoryMapEnabled} onChange={event => update('memoryMapEnabled', event.target.checked)} disabled={isSaving} />
          <Switch label="Memory locking" checked={draft.memoryLockEnabled} onChange={event => update('memoryLockEnabled', event.target.checked)} disabled={isSaving} />
        </div>
        <div className="model-profile-actions">
          <Button variant="primary" size="sm" onClick={() => { void submit(); }} disabled={isSaving}>{isSaving ? 'Saving…' : editing ? 'Save Changes' : 'Create Profile'}</Button>
          {editing && <Button variant="ghost" size="sm" onClick={onCancelEdit} disabled={isSaving}>Cancel</Button>}
        </div>
      </Stack>
    </section>
  );
}

export function ModelProfilesPanel({ modelId }: ModelProfilesPanelProps): ReactElement {
  const [profiles, setProfiles] = useState<ModelProfile[]>([]);
  const [includeArchived, setIncludeArchived] = useState(false);
  const [editing, setEditing] = useState<ModelProfile | null>(null);
  const [recommendation, setRecommendation] = useState<ProfileRecommendation | null>(null);
  const [memoryEstimate, setMemoryEstimate] = useState<MemoryEstimate | null>(null);
  const [estimateContext, setEstimateContext] = useState(4096);
  const [compatibility, setCompatibility] = useState<Record<string, ProfileCompatibilityResult>>({});
  const [isLoading, setIsLoading] = useState(true);
  const [isWorking, setIsWorking] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const load = useCallback(async () => {
    const bridge = window.sovereign?.modelProfiles;
    if (!bridge) { setError('Model profile management is unavailable.'); setIsLoading(false); return; }
    setIsLoading(true);
    setError(null);
    try {
      const result = await bridge.list(modelId, includeArchived);
      if (isBridgeError(result)) setError(result.error);
      else setProfiles(result);
    } catch {
      setError('Could not load model profiles.');
    } finally {
      setIsLoading(false);
    }
  }, [includeArchived, modelId]);

  useEffect(() => { void load(); }, [load]);

  const runAction = async (action: () => Promise<ModelProfileBridgeResult<object>>, success: string) => {
    setIsWorking(true); setError(null); setNotice(null);
    try {
      const result = await action();
      if (isBridgeError(result)) setError(result.error);
      else { setNotice(success); await load(); }
    } catch { setError('The profile operation could not be completed.'); }
    finally { setIsWorking(false); }
  };

  const handleSubmit = async (request: ProfileCreateRequest | ProfileUpdateRequest) => {
    const bridge = window.sovereign?.modelProfiles;
    if (!bridge) return;
    setIsWorking(true); setError(null); setNotice(null);
    try {
      const result = editing
        ? await bridge.update(editing.profile_id, request as ProfileUpdateRequest)
        : await bridge.create(modelId, request as ProfileCreateRequest);
      if (isBridgeError(result)) setError(result.error);
      else { setNotice(editing ? 'Profile updated.' : 'Profile created.'); setEditing(null); await load(); }
    } catch { setError('Could not save the profile.'); }
    finally { setIsWorking(false); }
  };

  const handleRecommend = async () => {
    const bridge = window.sovereign?.modelProfiles;
    if (!bridge) return;
    setIsWorking(true); setError(null); setNotice(null);
    try {
      const result = await bridge.recommend(modelId);
      if (isBridgeError(result)) setError(result.error);
      else { setRecommendation(result); setNotice('Recommendation ready. Review it before applying.'); }
    } catch { setError('Could not create a profile recommendation.'); }
    finally { setIsWorking(false); }
  };

  const handleEstimate = async () => {
    const bridge = window.sovereign?.modelProfiles;
    if (!bridge) return;
    if (!Number.isInteger(estimateContext) || estimateContext < PROFILE_LIMITS.CONTEXT_MIN || estimateContext > PROFILE_LIMITS.CONTEXT_MAX) { setError(`Context size must be between ${PROFILE_LIMITS.CONTEXT_MIN} and ${PROFILE_LIMITS.CONTEXT_MAX}.`); return; }
    setIsWorking(true); setError(null);
    try {
      const result = await bridge.getMemoryEstimate(modelId, estimateContext);
      if (isBridgeError(result)) setError(result.error); else setMemoryEstimate(result);
    } catch { setError('Could not estimate memory.'); }
    finally { setIsWorking(false); }
  };

  const handleCompatibility = async (profileId: string) => {
    const bridge = window.sovereign?.modelProfiles;
    if (!bridge) return;
    setIsWorking(true); setError(null);
    try {
      const result = await bridge.getCompatibility(profileId);
      if (isBridgeError(result)) setError(result.error);
      else setCompatibility(current => ({ ...current, [profileId]: result }));
    } catch { setError('Could not check profile compatibility.'); }
    finally { setIsWorking(false); }
  };

  return (
    <section aria-labelledby={`profiles-heading-${modelId}`} style={{ borderTop: '1px solid var(--sov-color-border-subtle)', paddingTop: 'var(--sov-space-5)' }}>
      <div className="model-profile-section-heading">
        <h3 id={`profiles-heading-${modelId}`}>Profiles</h3>
        <div className="model-profile-actions">
          <Button variant="ghost" size="sm" onClick={() => { void handleRecommend(); }} disabled={isWorking}>Recommend</Button>
          <Switch label="Show archived" checked={includeArchived} onChange={event => setIncludeArchived(event.target.checked)} disabled={isWorking} />
        </div>
      </div>
      {error && <Alert intent="danger">{error}</Alert>}
      {notice && <Alert intent="success">{notice}</Alert>}

      {recommendation && (
        <Alert intent="info" title={`Recommendation: ${recommendation.confidence} confidence`}>
          {recommendation.reasons.join(' ') || 'Hardware-aware settings are available for review.'}
          {recommendation.warnings.length > 0 && ` Warnings: ${recommendation.warnings.join(' ')}`}
        </Alert>
      )}

      <div className="model-profile-memory">
        <FormField label="Memory estimate context" description="Advisory estimate; actual use can vary."><TextInput type="number" value={estimateContext} onChange={event => setEstimateContext(Number(event.target.value))} min={PROFILE_LIMITS.CONTEXT_MIN} max={PROFILE_LIMITS.CONTEXT_MAX} disabled={isWorking} /></FormField>
        <Button variant="ghost" size="sm" onClick={() => { void handleEstimate(); }} disabled={isWorking}>Estimate Memory</Button>
        {memoryEstimate && <p aria-live="polite">Minimum: <strong>{formatBytes(memoryEstimate.estimated_minimum_bytes)}</strong>; recommended: <strong>{formatBytes(memoryEstimate.estimated_recommended_bytes)}</strong> ({memoryEstimate.confidence} confidence).</p>}
      </div>

      <ProfileForm editing={editing} recommendation={recommendation} isSaving={isWorking} onSubmit={handleSubmit} onCancelEdit={() => setEditing(null)} />

      {isLoading ? (
        <div style={{ padding: 'var(--sov-space-4) 0' }}><Spinner size="sm" label="Loading profiles" /></div>
      ) : profiles.length === 0 ? (
        <p className="model-profile-empty">No profiles yet. Create one to store reusable runtime settings.</p>
      ) : (
        <ul className="model-profile-list" aria-label="Model profiles">
          {profiles.map(profile => {
            const result = compatibility[profile.profile_id];
            const intent = result?.compatibility_state === 'compatible' ? 'success' : result?.compatibility_state === 'incompatible' ? 'danger' : 'warning';
            return (
              <li key={profile.profile_id} className="model-profile-item">
                <div className="model-profile-section-heading">
                  <div>
                    <h4>{profile.name}</h4>
                    <p>{profile.runtime_adapter_id} · {profile.compute_mode} · {profile.context_size.toLocaleString()} context</p>
                  </div>
                  <div className="model-profile-actions">
                    {profile.is_default && <StatusBadge intent="success" label="Default" compact />}
                    <StatusBadge intent={profile.status === 'active' ? 'available' : 'placeholder'} label={profile.status} compact />
                  </div>
                </div>
                {profile.description && <p>{profile.description}</p>}
                {result && (
                  <Alert intent={result.compatibility_state === 'incompatible' ? 'danger' : result.compatibility_state === 'compatible' ? 'success' : 'warning'} title={`Compatibility: ${result.compatibility_state}`}>
                    {[...result.reasons, ...result.warnings].join(' ') || 'No compatibility concerns reported.'}
                  </Alert>
                )}
                <div className="model-profile-actions">
                  {profile.status === 'active' && <Button variant="ghost" size="sm" onClick={() => setEditing(profile)} disabled={isWorking}>Edit</Button>}
                  {profile.status === 'active' && <Button variant="ghost" size="sm" onClick={() => { void runAction(() => window.sovereign.modelProfiles!.duplicate(profile.profile_id, `${profile.name} copy`), 'Profile duplicated.'); }} disabled={isWorking}>Duplicate</Button>}
                  {profile.status === 'active' && !profile.is_default && <Button variant="ghost" size="sm" onClick={() => { void runAction(() => window.sovereign.modelProfiles!.setDefault(profile.profile_id, profile.revision), 'Default profile updated.'); }} disabled={isWorking}>Set Default</Button>}
                  <Button variant="ghost" size="sm" onClick={() => { void handleCompatibility(profile.profile_id); }} disabled={isWorking}>Check Compatibility</Button>
                  {profile.status === 'active' && <Button variant="ghost" size="sm" onClick={() => { void runAction(() => window.sovereign.modelProfiles!.test(profile.profile_id), 'Profile test queued.'); }} disabled={isWorking || result === undefined || result.compatibility_state === 'incompatible' || result.compatibility_state === 'unknown'}>Test</Button>}
                  {profile.status === 'active'
                    ? <Button variant="ghost" size="sm" onClick={() => { void runAction(() => window.sovereign.modelProfiles!.archive(profile.profile_id), 'Profile archived.'); }} disabled={isWorking || profile.is_default}>Archive</Button>
                    : <Button variant="ghost" size="sm" onClick={() => { void runAction(() => window.sovereign.modelProfiles!.restore(profile.profile_id), 'Profile restored.'); }} disabled={isWorking}>Restore</Button>}
                </div>
                {result && <span className="model-profile-visually-hidden">Compatibility intent: {intent}</span>}
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}