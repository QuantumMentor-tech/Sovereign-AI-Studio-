import type { ReactElement } from 'react';
import { Alert } from '@sovereign/design-system';
import { LOCAL_PERSISTENCE_NOTICE_TEXT } from '../../shared/session-contracts.js';

export function LocalPersistenceNotice(): ReactElement {
  return (
    <Alert intent="info" data-testid="local-persistence-notice">
      {LOCAL_PERSISTENCE_NOTICE_TEXT}
    </Alert>
  );
}
