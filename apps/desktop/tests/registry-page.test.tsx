/**
 * Registry page — Step 28.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { RegistryPage } from '../src/renderer/registry/registry-page.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function Wrapper(): ReactElement {
  return <BackendStatusProvider><RegistryPage /></BackendStatusProvider>;
}

describe('RegistryPage', () => {
  it('renders without crashing', () => {
    const { container } = render(<Wrapper />);
    expect(container).toBeTruthy();
  });

  it('has one h2 heading', () => {
    const { container } = render(<Wrapper />);
    const h2 = container.querySelectorAll('h2');
    expect(h2).toHaveLength(1);
  });

  it('has three tabs: Models, Datasets, Artifacts', () => {
    const { getByRole } = render(<Wrapper />);
    expect(getByRole('tab', { name: /models/i })).toBeInTheDocument();
    expect(getByRole('tab', { name: /datasets/i })).toBeInTheDocument();
    expect(getByRole('tab', { name: /artifacts/i })).toBeInTheDocument();
  });

  it('has tablist with accessible label', () => {
    const { getByRole } = render(<Wrapper />);
    expect(getByRole('tablist')).toBeInTheDocument();
  });

  it('has Project ID input', () => {
    const { getByLabelText } = render(<Wrapper />);
    expect(getByLabelText(/project id/i)).toBeInTheDocument();
  });

  it('has info banner about metadata-only nature', () => {
    const { container } = render(<Wrapper />);
    expect(container.textContent).toContain('metadata');
  });

  it('has no path or absolute_path in visible text', () => {
    const { container } = render(<Wrapper />);
    expect(container.textContent).not.toMatch(/absolute_path|source_path/i);
  });
});
