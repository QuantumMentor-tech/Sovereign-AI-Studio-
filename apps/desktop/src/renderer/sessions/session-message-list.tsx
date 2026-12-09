import type { ReactElement } from 'react';
import { Badge } from '@sovereign/design-system';
import type { SessionMessage } from '../../shared/session-contracts.js';

export interface SessionMessageListProps {
  readonly messages: readonly SessionMessage[];
  readonly includedMessageIds?: readonly string[] | undefined;
  readonly excludedMessageIds?: readonly string[] | undefined;
}

export function SessionMessageList({
  messages,
  includedMessageIds,
  excludedMessageIds,
}: SessionMessageListProps): ReactElement {
  const includedSet = includedMessageIds ? new Set(includedMessageIds) : null;
  const excludedSet = excludedMessageIds ? new Set(excludedMessageIds) : null;

  if (messages.length === 0) {
    return (
      <div className="sov-session-messages" aria-label="Session message history">
        <p style={{ margin: 0, color: 'var(--sov-color-text-tertiary)' }}>
          No messages yet. Enter a prompt below to run one-shot local generation.
        </p>
      </div>
    );
  }

  return (
    <div className="sov-session-messages" aria-label="Session message history">
      {messages.map((msg) => {
        const roleLabel = msg.role === 'user' ? 'User' : msg.role === 'assistant' ? 'Assistant' : 'System';
        const isExcluded = excludedSet?.has(msg.message_id) ?? false;
        const isIncluded = includedSet?.has(msg.message_id) ?? false;
        return (
          <article
            key={msg.message_id}
            className="sov-session-message"
            aria-label={`${roleLabel} message ${msg.sequence_number}`}
          >
            <div className="sov-session-message-meta">
              <Badge>{roleLabel}</Badge>
              <span>#{msg.sequence_number}</span>
              <span>
                ~{msg.token_estimate} tokens ({msg.token_estimate_confidence})
              </span>
              {isIncluded && <Badge>In context</Badge>}
              {isExcluded && <Badge>Excluded from context</Badge>}
            </div>
            <div>{msg.content}</div>
          </article>
        );
      })}
    </div>
  );
}
