import type { ReactElement } from 'react';
import { Card, Stack, StatusBadge } from '@sovereign/design-system';
import type { TaskCatalogEntry } from '../../shared/task-contracts.js';

interface TaskCatalogPanelProps {
  readonly tasks: readonly TaskCatalogEntry[];
}

export function TaskCatalogPanel({ tasks }: TaskCatalogPanelProps): ReactElement {
  return (
    <div className="sov-activity-catalog">
      {tasks.map((task) => (
        <Card key={task.task_type} variant="raised" padding="md">
          <Card.Body>
            <Stack gap={2}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 'var(--sov-space-3)' }}>
                <span style={{ fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-secondary)' }}>
                  {task.display_name}
                </span>
                <StatusBadge intent="available" label={`v${task.task_version}`} compact />
              </div>
              <p style={{ margin: 0, fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
                {task.description}
              </p>
              <span style={{ fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
                Timeout: {task.timeout_seconds}s
              </span>
            </Stack>
          </Card.Body>
        </Card>
      ))}
    </div>
  );
}
