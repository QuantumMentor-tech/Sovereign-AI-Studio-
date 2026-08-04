import type { ReactElement } from 'react';
import { EmptyState, Button } from '@sovereign/design-system';

interface NotFoundPageProps {
  readonly routeId?: string;
  readonly onNavigateHome: () => void;
}

export function NotFoundPage({ onNavigateHome }: NotFoundPageProps): ReactElement {
  return (
    <EmptyState
      title="Page not found"
      description="The requested page does not exist or is not available in this version."
      action={
        <Button variant="primary" onClick={onNavigateHome}>
          Return to Home
        </Button>
      }
    />
  );
}
