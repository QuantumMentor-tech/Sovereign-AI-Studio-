/**
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { Badge, StatusBadge } from '@sovereign/design-system';

describe('Badge', () => {
  it('renders label text', () => {
    render(<Badge intent="success">Ready</Badge>);
    expect(screen.getByText('Ready')).toBeInTheDocument();
  });

  it('applies intent class', () => {
    const { container } = render(<Badge intent="danger">Error</Badge>);
    expect(container.firstChild as HTMLElement).toHaveClass('sov-badge--danger');
  });

  it('is non-interactive', () => {
    render(<Badge>Label</Badge>);
    expect(screen.queryByRole('button')).toBeNull();
  });
});

describe('StatusBadge', () => {
  it('renders text label', () => {
    render(<StatusBadge intent="available" label="Ready" />);
    expect(screen.getByText('Ready')).toBeInTheDocument();
  });

  it('renders dot indicator alongside label', () => {
    const { container } = render(<StatusBadge intent="offline" label="Offline" />);
    const dot = container.querySelector('.sov-status-badge__dot');
    expect(dot).not.toBeNull();
  });

  it('renders not-configured status', () => {
    render(<StatusBadge intent="not-configured" label="Not configured" />);
    expect(screen.getByText('Not configured')).toBeInTheDocument();
  });

  it('is non-interactive', () => {
    render(<StatusBadge intent="placeholder" label="Soon" />);
    expect(screen.queryByRole('button')).toBeNull();
  });

  it('renders compact mode', () => {
    const { container } = render(<StatusBadge intent="available" label="Available" compact />);
    expect(container.firstChild as HTMLElement).toHaveClass('sov-status-badge--compact');
  });
});
