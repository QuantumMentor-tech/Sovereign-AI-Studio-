/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import {
  IconButton, Button, FormField, TextInput, Checkbox, Switch,
  Tabs, Dialog, Spinner, Alert, EmptyState,
} from '@sovereign/design-system';

describe('Accessibility contracts', () => {
  it('IconButton has accessible name via aria-label', () => {
    render(<IconButton aria-label="Delete item" variant="ghost"><span>✕</span></IconButton>);
    expect(screen.getByRole('button', { name: 'Delete item' })).toBeInTheDocument();
  });

  it('Button uses native button semantics', () => {
    render(<Button>Save</Button>);
    expect(screen.getByRole('button')).not.toHaveAttribute('tabindex', '-1');
  });

  it('TextInput has associated label through FormField', () => {
    render(<FormField label="Email"><TextInput /></FormField>);
    expect(screen.getByLabelText('Email')).toBeInTheDocument();
  });

  it('Error message is associated with FormField control', () => {
    render(<FormField label="Name" errorMessage="Required"><TextInput /></FormField>);
    const input = screen.getByRole('textbox');
    const errorText = screen.getByText('Required');
    expect(input.getAttribute('aria-describedby')).toContain(errorText.id || '');
    expect(errorText).toBeInTheDocument();
  });

  it('Checkbox uses native input semantics', () => {
    render(<Checkbox label="Agree" />);
    const checkbox = screen.getByRole('checkbox', { name: 'Agree' });
    expect(checkbox.tagName.toLowerCase()).toBe('input');
  });

  it('Switch exposes checked state accessibly', () => {
    render(<Switch label="Enabled" checked={true} onChange={vi.fn()} readOnly />);
    expect(screen.getByRole('switch')).toBeChecked();
  });

  it('Tabs expose correct ARIA relationships', () => {
    render(<Tabs items={[
      { id: 'a', label: 'A', content: <span>PA</span> },
      { id: 'b', label: 'B', content: <span>PB</span> },
    ]} />);
    expect(screen.getByRole('tablist')).toBeInTheDocument();
    expect(screen.getAllByRole('tab').length).toBe(2);
    expect(screen.getAllByRole('tabpanel', { hidden: true }).length).toBe(2);
  });

  it('Dialog has title label', () => {
    render(<Dialog open={true} onOpenChange={vi.fn()} title="Confirm"><span>x</span></Dialog>);
    const dialog = document.querySelector('dialog');
    const labelledBy = dialog?.getAttribute('aria-labelledby');
    expect(labelledBy).toBeTruthy();
    const title = document.getElementById(labelledBy!);
    expect(title?.textContent).toBe('Confirm');
  });

  it('Spinner has status label', () => {
    render(<Spinner label="Loading content" />);
    expect(screen.getByRole('status', { name: 'Loading content' })).toBeInTheDocument();
  });

  it('Alert uses appropriate role for danger', () => {
    render(<Alert intent="danger">Critical error</Alert>);
    expect(screen.getByRole('alert')).toBeInTheDocument();
  });

  it('EmptyState title is a heading', () => {
    render(<EmptyState title="Nothing found" />);
    expect(screen.getByRole('heading', { name: 'Nothing found' })).toBeInTheDocument();
  });

  it('Disabled button is semantically disabled', () => {
    render(<Button disabled>Disabled</Button>);
    expect(screen.getByRole('button')).toBeDisabled();
  });
});
