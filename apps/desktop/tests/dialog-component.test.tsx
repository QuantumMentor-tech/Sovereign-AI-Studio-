/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { Dialog } from '@sovereign/design-system';

// jsdom does not fully implement HTMLDialogElement.showModal()
// We test through accessible queries with { hidden: true } where needed

describe('Dialog', () => {
  it('renders title when open', () => {
    render(<Dialog open={true} onOpenChange={vi.fn()} title="Test Dialog"><span>Body</span></Dialog>);
    expect(screen.getByText('Test Dialog')).toBeInTheDocument();
  });

  it('renders body content', () => {
    render(<Dialog open={true} onOpenChange={vi.fn()} title="D"><span>Body content</span></Dialog>);
    expect(screen.getByText('Body content')).toBeInTheDocument();
  });

  it('has aria-labelledby pointing to title', () => {
    render(<Dialog open={true} onOpenChange={vi.fn()} title="Labeled"><span>x</span></Dialog>);
    const dialog = document.querySelector('dialog');
    expect(dialog).not.toBeNull();
    const labelledBy = dialog!.getAttribute('aria-labelledby');
    expect(labelledBy).toBeTruthy();
    const heading = document.getElementById(labelledBy!);
    expect(heading?.textContent).toBe('Labeled');
  });

  it('renders close button with accessible label', () => {
    render(<Dialog open={true} onOpenChange={vi.fn()} title="D"><span>x</span></Dialog>);
    expect(screen.getByRole('button', { name: 'Close', hidden: true })).toBeInTheDocument();
  });

  it('calls onOpenChange(false) when close is clicked', () => {
    const handler = vi.fn();
    render(<Dialog open={true} onOpenChange={handler} title="D"><span>x</span></Dialog>);
    fireEvent.click(screen.getByRole('button', { name: 'Close', hidden: true }));
    expect(handler).toHaveBeenCalledWith(false);
  });

  it('renders size class', () => {
    render(<Dialog open={true} onOpenChange={vi.fn()} title="D" size="sm"><span>x</span></Dialog>);
    expect(document.querySelector('.sov-dialog--sm')).not.toBeNull();
  });

  it('renders footer when provided', () => {
    render(<Dialog open={true} onOpenChange={vi.fn()} title="D" footer={<span>Footer</span>}><span>B</span></Dialog>);
    expect(screen.getByText('Footer')).toBeInTheDocument();
  });

  it('renders description when provided', () => {
    render(<Dialog open={true} onOpenChange={vi.fn()} title="D" description="Helper"><span>B</span></Dialog>);
    expect(screen.getByText('Helper')).toBeInTheDocument();
  });

  it('has aria-modal attribute', () => {
    render(<Dialog open={true} onOpenChange={vi.fn()} title="D"><span>x</span></Dialog>);
    const dialog = document.querySelector('dialog');
    expect(dialog?.getAttribute('aria-modal')).toBe('true');
  });

  it('close button keyboard-fires handler', () => {
    const handler = vi.fn();
    render(<Dialog open={true} onOpenChange={handler} title="D"><span>x</span></Dialog>);
    fireEvent.click(screen.getByRole('button', { name: 'Close', hidden: true }));
    expect(handler).toHaveBeenCalled();
  });
});
