import type { ReactElement } from 'react';
import { Card, StatusBadge, Stack } from '@sovereign/design-system';
import { NAVIGATION_ITEMS } from '../navigation/navigation-registry.js';
import type { NavigationRouteId } from '../navigation/navigation-types.js';

interface QuickNavigationProps {
  readonly onNavigate: (id: NavigationRouteId) => void;
}

export function QuickNavigation({ onNavigate }: QuickNavigationProps): ReactElement {
  // Show all routes except home (current)
  const items = NAVIGATION_ITEMS.filter((item) => item.id !== 'home');

  return (
    <Card variant="raised" padding="md">
      <Card.Header>
        <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
          Quick Navigation
        </h3>
      </Card.Header>
      <Card.Body>
        <div className="sov-quick-nav-grid">
          {items.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => onNavigate(item.id)}
              className="sov-quick-nav-item"
            >
              <Stack gap={2}>
                <span style={{ fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-300)' }}>
                  {item.label}
                </span>
                <span style={{ color: 'var(--sov-color-text-tertiary)', fontSize: 'var(--sov-font-size-200)' }}>
                  {item.description}
                </span>
                {item.availability === 'placeholder' && (
                  <StatusBadge intent="placeholder" label={`Phase ${item.futureOwnerPhase}`} compact />
                )}
                {item.availability === 'available' && (
                  <StatusBadge intent="available" label="Available" compact />
                )}
              </Stack>
            </button>
          ))}
        </div>
      </Card.Body>
    </Card>
  );
}
