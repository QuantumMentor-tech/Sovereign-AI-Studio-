import { useEffect, useState, type ReactElement } from 'react';
import { Badge, Button, Card, Stack } from '@sovereign/design-system';
import type { PromptTemplate } from '../../shared/prompt-template-contracts.js';
import type { GenerationPreset } from '../../shared/generation-preset-contracts.js';
import type {
  ContextStrategy,
  GenerationSession,
  GenerationSessionUpdateRequest,
} from '../../shared/session-contracts.js';

export interface SessionEditorProps {
  readonly session: GenerationSession;
  readonly templates: readonly PromptTemplate[];
  readonly presets: readonly GenerationPreset[];
  readonly onSave: (req: GenerationSessionUpdateRequest) => Promise<void>;
  readonly onArchive: () => Promise<void>;
  readonly onRestore: () => Promise<void>;
}

export function SessionEditor({
  session,
  templates,
  presets,
  onSave,
  onArchive,
  onRestore,
}: SessionEditorProps): ReactElement {
  const [title, setTitle] = useState(session.title);
  const [systemInstruction, setSystemInstruction] = useState(session.system_instruction ?? '');
  const [promptTemplateId, setPromptTemplateId] = useState(session.prompt_template_id ?? '');
  const [presetId, setPresetId] = useState(session.generation_preset_id ?? '');
  const [contextStrategy, setContextStrategy] = useState<ContextStrategy>(session.context_strategy);
  const [confirmArchive, setConfirmArchive] = useState(false);

  useEffect(() => {
    setTitle(session.title);
    setSystemInstruction(session.system_instruction ?? '');
    setPromptTemplateId(session.prompt_template_id ?? '');
    setPresetId(session.generation_preset_id ?? '');
    setContextStrategy(session.context_strategy);
    setConfirmArchive(false);
  }, [session]);

  const activeTemplates = templates.filter((t) => t.status === 'active');
  const activePresets = presets.filter((p) => p.status === 'active');
  const isArchived = session.status === 'archived';

  const handleSave = async () => {
    await onSave({
      expected_revision: session.revision,
      title: title.trim() || 'Untitled Session',
      ...(systemInstruction ? { system_instruction: systemInstruction } : { clear_system_instruction: true }),
      ...(promptTemplateId ? { prompt_template_id: promptTemplateId } : { clear_prompt_template: true }),
      ...(presetId ? { generation_preset_id: presetId } : { clear_generation_preset: true }),
      context_strategy: contextStrategy,
    });
  };

  return (
    <Card>
      <Stack gap={3}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 'var(--sov-space-2)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--sov-space-2)' }}>
            <strong>Session Settings</strong>
            <Badge>Rev {session.revision}</Badge>
            <Badge>{session.status}</Badge>
          </div>
          <div style={{ display: 'flex', gap: 'var(--sov-space-2)' }}>
            {!isArchived ? (
              confirmArchive ? (
                <>
                  <Button variant="ghost" size="sm" onClick={() => setConfirmArchive(false)}>Cancel</Button>
                  <Button variant="primary" size="sm" onClick={() => void onArchive()}>Confirm Archive</Button>
                </>
              ) : (
                <Button variant="ghost" size="sm" onClick={() => setConfirmArchive(true)}>Archive Session</Button>
              )
            ) : (
              <Button variant="primary" size="sm" onClick={() => void onRestore()}>Restore Session</Button>
            )}
          </div>
        </div>

        <div className="sov-session-form-grid">
          <div className="sov-session-field">
            <label htmlFor="session-title-input">Session title</label>
            <input
              id="session-title-input"
              type="text"
              value={title}
              disabled={isArchived}
              onChange={(e) => setTitle(e.target.value)}
            />
          </div>

          <div className="sov-session-field">
            <label htmlFor="session-strategy-select">Context strategy</label>
            <select
              id="session-strategy-select"
              value={contextStrategy}
              disabled={isArchived}
              onChange={(e) => setContextStrategy(e.target.value as ContextStrategy)}
            >
              <option value="automatic-window">automatic-window</option>
              <option value="recent-messages">recent-messages</option>
              <option value="manual-selection">manual-selection</option>
            </select>
          </div>

          <div className="sov-session-field">
            <label htmlFor="session-template-select">Prompt template</label>
            <select
              id="session-template-select"
              value={promptTemplateId}
              disabled={isArchived}
              onChange={(e) => setPromptTemplateId(e.target.value)}
            >
              <option value="">None</option>
              {activeTemplates.map((t) => (
                <option key={t.template_id} value={t.template_id}>
                  {t.name} ({t.template_kind})
                </option>
              ))}
            </select>
          </div>

          <div className="sov-session-field">
            <label htmlFor="session-preset-select">Generation preset</label>
            <select
              id="session-preset-select"
              value={presetId}
              disabled={isArchived}
              onChange={(e) => setPresetId(e.target.value)}
            >
              <option value="">Default preset</option>
              {activePresets.map((p) => (
                <option key={p.preset_id} value={p.preset_id}>
                  {p.name} (max {p.maximum_new_tokens} tokens)
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="sov-session-field">
          <label htmlFor="session-system-instruction">System instruction</label>
          <textarea
            id="session-system-instruction"
            rows={2}
            value={systemInstruction}
            disabled={isArchived}
            onChange={(e) => setSystemInstruction(e.target.value)}
            placeholder="Optional persistent system behavior for this local session…"
          />
        </div>

        {!isArchived && (
          <div>
            <Button variant="ghost" size="sm" onClick={() => void handleSave()}>
              Save Session Settings
            </Button>
          </div>
        )}
      </Stack>
    </Card>
  );
}
