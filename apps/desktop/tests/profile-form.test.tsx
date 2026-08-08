/**
 * Profile form — Step 26.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { ProfileProvider } from '../src/renderer/profile/profile-context.js';
import { ProfileForm } from '../src/renderer/profile/profile-form.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function Wrapper(): ReactElement {
  return (
    <BackendStatusProvider>
      <ProfileProvider>
        <ProfileForm />
      </ProfileProvider>
    </BackendStatusProvider>
  );
}

describe('ProfileForm', () => {
  it('renders without crashing', () => {
    const { container } = render(<Wrapper />);
    expect(container).toBeTruthy();
  });

  it('has Display Name label', () => {
    const { getByLabelText } = render(<Wrapper />);
    expect(getByLabelText('Display Name')).toBeInTheDocument();
  });

  it('has Preferred Name label', () => {
    const { getByLabelText } = render(<Wrapper />);
    expect(getByLabelText('Preferred Name')).toBeInTheDocument();
  });

  it('has Time Zone label', () => {
    const { getByLabelText } = render(<Wrapper />);
    expect(getByLabelText(/Time Zone/i)).toBeInTheDocument();
  });

  it('has Save Profile button', () => {
    const { getByRole } = render(<Wrapper />);
    expect(getByRole('button', { name: /save profile/i })).toBeInTheDocument();
  });

  it('has Reset button', () => {
    const { getByRole } = render(<Wrapper />);
    expect(getByRole('button', { name: /reset/i })).toBeInTheDocument();
  });

  it('has no email or password field', () => {
    const { container } = render(<Wrapper />);
    expect(container.querySelector('input[type="email"]')).toBeNull();
    expect(container.querySelector('input[type="password"]')).toBeNull();
  });

  it('form is in a section landmark', () => {
    const { container } = render(<Wrapper />);
    expect(container.querySelector('section')).toBeTruthy();
  });
});
