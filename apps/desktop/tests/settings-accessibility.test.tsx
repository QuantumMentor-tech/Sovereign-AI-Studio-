/**
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import type { ReactElement } from 'react';
import { SettingsPage } from '../src/renderer/settings/settings-page.js';
import { SessionPreferencesProvider } from '../src/renderer/experience/session-preferences-context.js';

function wrapper({ children }: { readonly children: ReactElement }): ReactElement {
  return <SessionPreferencesProvider>{children}</SessionPreferencesProvider>;
}

describe('Settings accessibility', () => {
  it('tabs have correct roles', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={null} /> }));
    expect(screen.getByRole('tablist')).toBeInTheDocument();
    expect(screen.getAllByRole('tab').length).toBe(4);
  });

  it('privacy invariants are not interactive controls', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={null} /> }));
    fireEvent.click(screen.getByRole('tab', { name: /privacy/i }));
    // Privacy statuses should be badges/text, not inputs
    expect(screen.queryByRole('checkbox', { name: /local.only/i })).toBeNull();
    expect(screen.queryByRole('switch', { name: /telemetry/i })).toBeNull();
  });

  it('reset button is keyboard operable', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={null} /> }));
    const resetBtn = screen.getByRole('button', { name: /reset/i });
    expect(resetBtn.tagName.toLowerCase()).toBe('button');
    expect(resetBtn).not.toBeDisabled();
  });
});
