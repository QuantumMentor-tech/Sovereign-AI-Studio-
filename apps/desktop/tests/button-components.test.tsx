/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { Button, IconButton } from '@sovereign/design-system';

describe('Button', () => {
  it('default type is button', () => {
    render(<Button>Click</Button>);
    expect(screen.getByRole('button')).toHaveAttribute('type', 'button');
  });

  it('renders primary variant', () => {
    render(<Button variant="primary">Label</Button>);
    const btn = screen.getByRole('button');
    expect(btn.className).toContain('sov-button--primary');
  });

  it('renders ghost variant', () => {
    render(<Button variant="ghost">Label</Button>);
    expect(screen.getByRole('button').className).toContain('sov-button--ghost');
  });

  it('renders danger variant', () => {
    render(<Button variant="danger">Label</Button>);
    expect(screen.getByRole('button').className).toContain('sov-button--danger');
  });

  it('is disabled when disabled prop is true', () => {
    render(<Button disabled>Label</Button>);
    expect(screen.getByRole('button')).toBeDisabled();
  });

  it('has aria-busy when loading', () => {
    render(<Button loading>Loading</Button>);
    expect(screen.getByRole('button')).toHaveAttribute('aria-busy');
  });

  it('does not call onClick when loading', () => {
    const handler = vi.fn();
    render(<Button loading onClick={handler}>Label</Button>);
    fireEvent.click(screen.getByRole('button'));
    expect(handler).not.toHaveBeenCalled();
  });

  it('renders size classes', () => {
    render(<Button size="sm">Label</Button>);
    expect(screen.getByRole('button').className).toContain('sov-button--sm');
  });
});

describe('IconButton', () => {
  it('requires and uses aria-label', () => {
    render(
      <IconButton aria-label="Close dialog" variant="ghost" size="md">
        <span>✕</span>
      </IconButton>
    );
    expect(screen.getByRole('button', { name: 'Close dialog' })).toBeInTheDocument();
  });

  it('is disabled when disabled', () => {
    render(<IconButton aria-label="Action" disabled><span>+</span></IconButton>);
    expect(screen.getByRole('button')).toBeDisabled();
  });

  it('renders ghost variant', () => {
    render(<IconButton aria-label="Test" variant="ghost"><span>x</span></IconButton>);
    expect(screen.getByRole('button').className).toContain('sov-icon-button--ghost');
  });
});
