/**
 * Project form — Step 27.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { ProjectForm } from '../src/renderer/workspaces/project-form.js';

describe('ProjectForm', () => {
  it('renders without crashing', () => {
    const { container } = render(<ProjectForm />);
    expect(container).toBeTruthy();
  });

  it('has Project Name label', () => {
    const { getByLabelText } = render(<ProjectForm />);
    expect(getByLabelText(/project name/i)).toBeInTheDocument();
  });

  it('has Description label', () => {
    const { getByLabelText } = render(<ProjectForm />);
    expect(getByLabelText(/description/i)).toBeInTheDocument();
  });

  it('has Create Project button', () => {
    const { getByRole } = render(<ProjectForm />);
    expect(getByRole('button', { name: /create project/i })).toBeInTheDocument();
  });

  it('no filesystem fields', () => {
    const { container } = render(<ProjectForm />);
    expect(container.querySelector('input[type="file"]')).toBeNull();
  });
});
