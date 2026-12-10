import { useState, type ReactElement } from 'react';
import { Badge, Button, Stack } from '@sovereign/design-system';
import type { GenerationSession } from '../../shared/session-contracts.js';

export interface SessionListProps {
  readonly sessions: readonly GenerationSession[];
  readonly selectedSessionId: string | null;
  readonly search: string;
  readonly includeArchived: boolean;
  readonly onSearchChange: (val: string) => void;
  readonly onIncludeArchivedChange: (val: boolean) => void;
  readonly onSelect: (sessionId: string) => void;
  readonly onCreateClick: () => void;
}

export function SessionList({
  sessions,
  selectedSessionId,
  search,
  includeArchived,
  onSearchChange,
  onIncludeArchivedChange,
  onSelect,
  onCreateClick,
}: SessionListProps): ReactElement {
  const [filterText, setFilterText] = useState(search);

  const visible = sessions.filter((s) => {
    if (!includeArchived && s.status === 'archived') return false;
    if (filterText.trim() && !s.title.toLowerCase().includes(filterText.trim().toLowerCase())) {
      return false;
    }
    return true;
  });

  return (
    <nav aria-label="Local sessions" className="sov-session-nav">
      <Stack gap={2}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <strong>Sessions ({visible.length})</strong>
          <Button variant="primary" size="sm" onClick={onCreateClick}>
            New Session
          </Button>
        </div>

        <div className="sov-session-field">
          <label htmlFor="session-search-input">Search sessions</label>
          <input
            id="session-search-input"
            type="search"
            value={filterText}
            onChange={(e) => {
              setFilterText(e.target.value);
              onSearchChange(e.target.value);
            }}
            placeholder="Filter by title…"
          />
        </div>

        <label style={{ display: 'flex', alignItems: 'center', gap: 'var(--sov-space-2)', fontSize: 'var(--sov-font-size-200)' }}>
          <input
            type="checkbox"
            checked={includeArchived}
            onChange={(e) => onIncludeArchivedChange(e.target.checked)}
          />
          Show archived
        </label>

        {visible.length === 0 ? (
          <p style={{ margin: 0, fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
            No local sessions match the current filter.
          </p>
        ) : (
          <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: 'var(--sov-space-1)' }}>
            {visible.map((s) => {
              const isSelected = s.session_id === selectedSessionId;
              return (
                <li key={s.session_id}>
                  <button
                    type="button"
                    className="sov-session-nav-item"
                    aria-current={isSelected ? 'true' : undefined}
                    onClick={() => onSelect(s.session_id)}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', gap: 'var(--sov-space-2)' }}>
                      <span>{s.title}</span>
                      {s.status === 'archived' && <Badge>Archived</Badge>}
                    </div>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </Stack>
    </nav>
  );
}
