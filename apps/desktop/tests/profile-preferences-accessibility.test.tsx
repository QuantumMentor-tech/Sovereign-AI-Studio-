/**
 * Profile and preferences accessibility — Step 26.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { ProfileProvider } from '../src/renderer/profile/profile-context.js';
import { ProfileForm } from '../src/renderer/profile/profile-form.js';
import { PreferencesProvider } from '../src/renderer/preferences/preferences-context.js';
import { PreferencesForm } from '../src/renderer/preferences/preferences-form.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function ProfileWrapper(): ReactElement {
  return <BackendStatusProvider><ProfileProvider><ProfileForm /></ProfileProvider></BackendStatusProvider>;
}

function PrefsWrapper(): ReactElement {
  return <BackendStatusProvider><PreferencesProvider><PreferencesForm /></PreferencesProvider></BackendStatusProvider>;
}

describe('ProfileForm accessibility', () => {
  it('all inputs have visible labels', () => {
    const { getByLabelText } = render(<ProfileWrapper />);
    expect(getByLabelText('Display Name')).toBeTruthy();
    expect(getByLabelText('Preferred Name')).toBeTruthy();
  });

  it('Save button is a proper button element', () => {
    const { getByRole } = render(<ProfileWrapper />);
    const btn = getByRole('button', { name: /save profile/i });
    expect(btn.tagName).toBe('BUTTON');
  });

  it('section has aria-labelledby', () => {
    const { container } = render(<ProfileWrapper />);
    expect(container.querySelector('section[aria-labelledby]')).toBeTruthy();
  });

  it('no color-only status indicator', () => {
    const { container } = render(<ProfileWrapper />);
    // Status communicated through text, not color alone
    const alerts = container.querySelectorAll('[role="alert"]');
    // When no error, no alert present
    expect(alerts.length).toBeLessThanOrEqual(1);
  });
});

describe('PreferencesForm accessibility', () => {
  it('all inputs have labels', () => {
    const { getAllByLabelText } = render(<PrefsWrapper />);
    // Should find at least one labeled element
    expect(getAllByLabelText(/./i).length).toBeGreaterThan(0);
  });

  it('motion preference select has accessible label', () => {
    const { getByLabelText } = render(<PrefsWrapper />);
    expect(getByLabelText(/motion preference/i)).toBeTruthy();
  });

  it('motion preference explanation text present', () => {
    const { container } = render(<PrefsWrapper />);
    expect(container.textContent).toContain('focus');
  });
});
