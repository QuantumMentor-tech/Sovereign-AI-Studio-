import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
/* Design system must load before desktop styles */
import '@sovereign/design-system/index.css';
import './styles/global.css';
import './styles/brand-application.css';
import './styles/navigation.css';
import './styles/workspace.css';
import './styles/app-shell.css';
import './styles/status-patterns.css';
import './styles/session-preferences.css';
import './styles/dashboard.css';
import './styles/onboarding.css';
import './styles/settings.css';
import './styles/backend-status.css';
import './styles/activity.css';
import './styles/sessions.css';
import './styles/generation-streaming.css';
import { App } from './app.js';
import { ErrorBoundary } from './error-boundary.js';

const rootElement = document.getElementById('root');

if (rootElement === null) {
  throw new Error('[renderer] Root element #root not found in the DOM.');
}

createRoot(rootElement).render(
  <StrictMode>
    <ErrorBoundary>
      <App />
    </ErrorBoundary>
  </StrictMode>
);
