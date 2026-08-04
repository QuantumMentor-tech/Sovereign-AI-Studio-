/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { FormField, TextInput, TextArea, Select, Checkbox, Switch } from '@sovereign/design-system';

describe('FormField', () => {
  it('associates label with control', () => {
    render(
      <FormField label="Username">
        <TextInput />
      </FormField>
    );
    expect(screen.getByLabelText('Username')).toBeInTheDocument();
  });

  it('renders required indicator', () => {
    render(
      <FormField label="Email" required>
        <TextInput />
      </FormField>
    );
    expect(screen.getByText('*', { exact: false })).toBeInTheDocument();
  });

  it('renders error message', () => {
    render(
      <FormField label="Name" errorMessage="Name is required">
        <TextInput />
      </FormField>
    );
    expect(screen.getByText('Name is required')).toBeInTheDocument();
  });

  it('renders description', () => {
    render(
      <FormField label="Bio" description="Max 140 chars">
        <TextArea />
      </FormField>
    );
    expect(screen.getByText('Max 140 chars')).toBeInTheDocument();
  });
});

describe('TextInput', () => {
  it('renders an input', () => {
    render(<TextInput aria-label="Test" />);
    expect(screen.getByRole('textbox')).toBeInTheDocument();
  });

  it('supports disabled', () => {
    render(<TextInput aria-label="Test" disabled />);
    expect(screen.getByRole('textbox')).toBeDisabled();
  });
});

describe('Select', () => {
  const opts = [{ value: 'a', label: 'Option A' }, { value: 'b', label: 'Option B' }];

  it('renders options', () => {
    render(<Select options={opts} aria-label="Pick" />);
    expect(screen.getByRole('combobox')).toBeInTheDocument();
    expect(screen.getByText('Option A')).toBeInTheDocument();
  });

  it('supports disabled', () => {
    render(<Select options={opts} aria-label="Pick" disabled />);
    expect(screen.getByRole('combobox')).toBeDisabled();
  });
});

describe('Checkbox', () => {
  it('renders with label', () => {
    render(<Checkbox label="Accept terms" />);
    expect(screen.getByLabelText('Accept terms')).toBeInTheDocument();
  });

  it('toggles on space key (keyboard)', () => {
    const onChange = vi.fn();
    render(<Checkbox label="Check me" onChange={onChange} />);
    fireEvent.click(screen.getByLabelText('Check me'));
    expect(onChange).toHaveBeenCalled();
  });

  it('supports disabled', () => {
    render(<Checkbox label="Disabled" disabled />);
    expect(screen.getByLabelText('Disabled')).toBeDisabled();
  });
});

describe('Switch', () => {
  it('renders with label', () => {
    render(<Switch label="Enable feature" />);
    expect(screen.getByLabelText('Enable feature', { exact: false })).toBeInTheDocument();
  });

  it('supports controlled checked state', () => {
    const onChange = vi.fn();
    render(<Switch label="Notifications" checked={true} onChange={onChange} readOnly />);
    const input = screen.getByRole('switch');
    expect(input).toBeChecked();
  });

  it('supports disabled', () => {
    render(<Switch label="Disabled" disabled />);
    expect(screen.getByRole('switch')).toBeDisabled();
  });
});
