import { useRef, type ReactElement } from 'react';
import { Button, Stack } from '@sovereign/design-system';
import { SESSION_LIMITS } from '../../shared/session-contracts.js';

export interface SessionComposerProps {
  readonly draft: string;
  readonly isGenerating: boolean;
  readonly disabled: boolean;
  readonly onDraftChange: (value: string) => void;
  readonly onSend: () => Promise<void>;
}

export function SessionComposer({
  draft,
  isGenerating,
  disabled,
  onDraftChange,
  onSend,
}: SessionComposerProps): ReactElement {
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const canSend = !disabled && !isGenerating && draft.trim().length > 0 && draft.length <= SESSION_LIMITS.MESSAGE_CONTENT_MAX;

  const handleSubmit = async () => {
    if (!canSend) return;
    await onSend();
    textareaRef.current?.focus();
  };

  return (
    <Stack gap={2}>
      <div className="sov-session-field">
        <label htmlFor="session-composer-input">Prompt message</label>
        <textarea
          ref={textareaRef}
          id="session-composer-input"
          rows={4}
          value={draft}
          maxLength={SESSION_LIMITS.MESSAGE_CONTENT_MAX}
          disabled={disabled || isGenerating}
          onChange={(e) => onDraftChange(e.target.value)}
          placeholder="Enter a local prompt (no file attachments, tools, or external providers)…"
        />
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 'var(--sov-space-2)' }}>
        <span style={{ fontSize: 'var(--sov-font-size-100, 0.75rem)', color: 'var(--sov-color-text-tertiary)' }}>
          {draft.length} / {SESSION_LIMITS.MESSAGE_CONTENT_MAX} characters
        </span>
        <Button
          variant="primary"
          size="sm"
          disabled={!canSend}
          onClick={() => void handleSubmit()}
        >
          {isGenerating ? 'Generating…' : 'Send'}
        </Button>
      </div>
    </Stack>
  );
}
