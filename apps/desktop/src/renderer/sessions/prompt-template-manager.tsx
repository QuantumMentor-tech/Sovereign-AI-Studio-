import { useState, type ReactElement } from 'react';
import { Badge, Button, Card, Stack } from '@sovereign/design-system';
import type {
  PromptTemplate,
  PromptTemplateCreateRequest,
  PromptTemplateKind,
} from '../../shared/prompt-template-contracts.js';

export interface PromptTemplateManagerProps {
  readonly projectId: string;
  readonly templates: readonly PromptTemplate[];
  readonly onCreate: (req: PromptTemplateCreateRequest) => Promise<PromptTemplate | null>;
  readonly onArchive: (templateId: string, revision: number) => Promise<void>;
  readonly onRestore: (templateId: string, revision: number) => Promise<void>;
}

export function PromptTemplateManager({
  projectId,
  templates,
  onCreate,
  onArchive,
  onRestore,
}: PromptTemplateManagerProps): ReactElement {
  const [name, setName] = useState('');
  const [kind, setKind] = useState<PromptTemplateKind>('instruction');
  const [description, setDescription] = useState('');
  const [content, setContent] = useState('');

  const handleCreate = async () => {
    if (!projectId.trim() || !name.trim() || !content.trim()) return;
    const created = await onCreate({
      project_id: projectId.trim(),
      name: name.trim(),
      description: description.trim() || null,
      template_kind: kind,
      content,
    });
    if (created) {
      setName('');
      setDescription('');
      setContent('');
    }
  };

  return (
    <Card>
      <Stack gap={3}>
        <strong>Prompt Templates</strong>
        <div className="sov-session-form-grid">
          <div className="sov-session-field">
            <label htmlFor="tpl-name-input">Template name</label>
            <input id="tpl-name-input" type="text" value={name} onChange={(e) => setName(e.target.value)} />
          </div>
          <div className="sov-session-field">
            <label htmlFor="tpl-kind-select">Template kind</label>
            <select id="tpl-kind-select" value={kind} onChange={(e) => setKind(e.target.value as PromptTemplateKind)}>
              <option value="system">system</option>
              <option value="instruction">instruction</option>
              <option value="user">user</option>
            </select>
          </div>
          <div className="sov-session-field">
            <label htmlFor="tpl-desc-input">Description</label>
            <input id="tpl-desc-input" type="text" value={description} onChange={(e) => setDescription(e.target.value)} />
          </div>
        </div>
        <div className="sov-session-field">
          <label htmlFor="tpl-content-input">Template fragment content</label>
          <textarea
            id="tpl-content-input"
            rows={3}
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Plain text fragment (no dynamic expressions)…"
          />
        </div>
        <div>
          <Button variant="primary" size="sm" onClick={() => void handleCreate()} disabled={!projectId.trim() || !name.trim() || !content.trim()}>
            Save Prompt Template
          </Button>
        </div>

        <Stack gap={2}>
          {templates.map((t) => (
            <div key={t.template_id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 'var(--sov-space-2)', flexWrap: 'wrap' }}>
              <div>
                <strong>{t.name}</strong> <Badge>{t.template_kind}</Badge> <Badge>{t.status}</Badge>
              </div>
              {t.status === 'active' ? (
                <Button variant="ghost" size="sm" onClick={() => void onArchive(t.template_id, t.revision)}>Archive</Button>
              ) : (
                <Button variant="ghost" size="sm" onClick={() => void onRestore(t.template_id, t.revision)}>Restore</Button>
              )}
            </div>
          ))}
        </Stack>
      </Stack>
    </Card>
  );
}
