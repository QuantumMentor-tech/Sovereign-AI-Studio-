import { useState, type ReactElement } from 'react';
import { Alert, Badge, Button, Card, Stack } from '@sovereign/design-system';
import type {
  GenerationPreset,
  GenerationPresetCreateRequest,
  PresetCompatibilityResult,
} from '../../shared/generation-preset-contracts.js';

export interface GenerationPresetManagerProps {
  readonly projectId: string;
  readonly presets: readonly GenerationPreset[];
  readonly compatibility: PresetCompatibilityResult | null;
  readonly onCreate: (req: GenerationPresetCreateRequest) => Promise<GenerationPreset | null>;
  readonly onArchive: (presetId: string, revision: number) => Promise<void>;
  readonly onRestore: (presetId: string, revision: number) => Promise<void>;
  readonly onCheckCompatibility: (presetId: string, adapterId: string) => Promise<PresetCompatibilityResult | null>;
}

export function GenerationPresetManager({
  projectId,
  presets,
  compatibility,
  onCreate,
  onArchive,
  onRestore,
  onCheckCompatibility,
}: GenerationPresetManagerProps): ReactElement {
  const [name, setName] = useState('');
  const [temperature, setTemperature] = useState('0.7');
  const [topP, setTopP] = useState('0.9');
  const [topK, setTopK] = useState('40');
  const [repPenalty, setRepPenalty] = useState('1.1');
  const [maxNewTokens, setMaxNewTokens] = useState('512');
  const [adapterId, setAdapterId] = useState('llama-cpp');

  const handleCreate = async () => {
    if (!projectId.trim() || !name.trim()) return;
    const created = await onCreate({
      project_id: projectId.trim(),
      name: name.trim(),
      temperature: Number(temperature),
      top_p: Number(topP),
      top_k: Number(topK),
      repetition_penalty: Number(repPenalty),
      maximum_new_tokens: Number(maxNewTokens),
      stop_sequences: [],
    });
    if (created) setName('');
  };

  return (
    <Card>
      <Stack gap={3}>
        <strong>Generation Presets</strong>
        <div className="sov-session-form-grid">
          <div className="sov-session-field">
            <label htmlFor="preset-name-input">Preset name</label>
            <input id="preset-name-input" type="text" value={name} onChange={(e) => setName(e.target.value)} />
          </div>
          <div className="sov-session-field">
            <label htmlFor="preset-temp-input">Temperature (0.0–2.0)</label>
            <input id="preset-temp-input" type="number" step="0.1" min="0" max="2" value={temperature} onChange={(e) => setTemperature(e.target.value)} />
          </div>
          <div className="sov-session-field">
            <label htmlFor="preset-top-p-input">Top-p (0.01–1.0)</label>
            <input id="preset-top-p-input" type="number" step="0.05" min="0.01" max="1" value={topP} onChange={(e) => setTopP(e.target.value)} />
          </div>
          <div className="sov-session-field">
            <label htmlFor="preset-top-k-input">Top-k (0–500)</label>
            <input id="preset-top-k-input" type="number" min="0" max="500" value={topK} onChange={(e) => setTopK(e.target.value)} />
          </div>
          <div className="sov-session-field">
            <label htmlFor="preset-rep-input">Repetition penalty (0.5–2.0)</label>
            <input id="preset-rep-input" type="number" step="0.05" min="0.5" max="2" value={repPenalty} onChange={(e) => setRepPenalty(e.target.value)} />
          </div>
          <div className="sov-session-field">
            <label htmlFor="preset-max-tokens-input">Max new tokens (1–2048)</label>
            <input id="preset-max-tokens-input" type="number" min="1" max="2048" value={maxNewTokens} onChange={(e) => setMaxNewTokens(e.target.value)} />
          </div>
        </div>
        <div>
          <Button variant="primary" size="sm" onClick={() => void handleCreate()} disabled={!projectId.trim() || !name.trim()}>
            Save Generation Preset
          </Button>
        </div>

        <div className="sov-session-field" style={{ maxWidth: '240px' }}>
          <label htmlFor="preset-compat-adapter">Adapter compatibility target</label>
          <select id="preset-compat-adapter" value={adapterId} onChange={(e) => setAdapterId(e.target.value)}>
            <option value="llama-cpp">llama-cpp</option>
            <option value="transformers">transformers</option>
          </select>
        </div>

        <Stack gap={2}>
          {presets.map((p) => (
            <div key={p.preset_id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 'var(--sov-space-2)', flexWrap: 'wrap' }}>
              <div>
                <strong>{p.name}</strong> <Badge>temp {p.temperature}</Badge> <Badge>max {p.maximum_new_tokens}</Badge> <Badge>{p.status}</Badge>
              </div>
              <div style={{ display: 'flex', gap: 'var(--sov-space-2)' }}>
                <Button variant="ghost" size="sm" onClick={() => void onCheckCompatibility(p.preset_id, adapterId)}>
                  Check Compatibility
                </Button>
                {p.status === 'active' ? (
                  <Button variant="ghost" size="sm" onClick={() => void onArchive(p.preset_id, p.revision)}>Archive</Button>
                ) : (
                  <Button variant="ghost" size="sm" onClick={() => void onRestore(p.preset_id, p.revision)}>Restore</Button>
                )}
              </div>
            </div>
          ))}
        </Stack>

        {compatibility && (
          <Alert intent={compatibility.overall_state === 'unsupported' ? 'warning' : 'info'}>
            <div>
              Compatibility for <strong>{compatibility.runtime_adapter_id}</strong>: {compatibility.overall_state}
            </div>
            {compatibility.warnings.length > 0 && (
              <ul style={{ margin: 'var(--sov-space-1) 0 0', paddingLeft: '1.25rem' }}>
                {compatibility.warnings.map((w, i) => <li key={i}>{w}</li>)}
              </ul>
            )}
          </Alert>
        )}
      </Stack>
    </Card>
  );
}
