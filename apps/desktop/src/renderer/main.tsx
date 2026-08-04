import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './styles/global.css';
import './styles/navigation.css';
import './styles/workspace.css';
import './styles/app-shell.css';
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
