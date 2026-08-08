/**
 * Preferences form — Step 26.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { PreferencesProvider } from '../src/renderer/preferences/preferences-context.js';
import { PreferencesForm } from '../src/renderer/preferences/preferences-form.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function Wrapper(): ReactElement {
  return (
    <BackendStatusProvider>
      <PreferencesProvider>
        <PreferencesForm />
      </PreferencesProvider>
    </BackendStatusProvider>
  );
}

describe('PreferencesForm', () => {
  it('renders without crashing', () => {
    const { container } = render(<Wrapper />);
    expect(container).toBeTruthy();
  });

  it('has sidebar collapsed checkbox with label', () => {
    const { getByLabelText } = render(<Wrapper />);
    expect(getByLabelText(/sidebar collapsed/i)).toBeInTheDocument();
  });

  it('has restore last route checkbox', () => {
    const { getByLabelText } = render(<Wrapper />);
    expect(getByLabelText(/restore last/i)).toBeInTheDocument();
  });

  it('has motion preference select', () => {
    const { getByLabelText } = render(<Wrapper />);
    expect(getByLabelText(/motion preference/i)).toBeInTheDocument();
  });

  it('has motion options: system, reduced, full', () => {
    const { getByLabelText } = render(<Wrapper />);
    const select = getByLabelText(/motion preference/i) as HTMLSelectElement;
    const options = Array.from(select.options).map(o => o.value);
    expect(options).toContain('system');
    expect(options).toContain('reduced');
    expect(options).toContain('full');
  });

  it('has Save Preferences button', () => {
    const { getByRole } = render(<Wrapper />);
    expect(getByRole('button', { name: /save preferences/i })).toBeInTheDocument();
  });

  it('has no theme selector', () => {
    const { container } = render(<Wrapper />);
    expect(container.textContent).not.toMatch(/light theme|dark theme|theme selector/i);
  });
});
