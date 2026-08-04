/**
 * Sidebar component tests.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { Sidebar } from '../src/renderer/layout/sidebar.js';

function renderSidebar(isExpanded = true) {
  const onNavigate = vi.fn();
  const onToggle = vi.fn();
  render(
    <Sidebar
      activeRouteId="home"
      isExpanded={isExpanded}
      onNavigate={onNavigate}
      onToggle={onToggle}
    />
  );
  return { onNavigate, onToggle };
}

describe('Sidebar', () => {
  it('renders product name in expanded state', () => {
    renderSidebar(true);
    expect(screen.getByText('Sovereign')).toBeInTheDocument();
  });

  it('renders navigation groups', () => {
    renderSidebar(true);
    expect(screen.getByRole('navigation', { name: /primary navigation/i })).toBeInTheDocument();
  });

  it('renders all navigation items', () => {
    renderSidebar(true);
    const items = screen.getAllByRole('menuitem');
    expect(items.length).toBeGreaterThanOrEqual(9);
  });

  it('active item has aria-current=page', () => {
    renderSidebar(true);
    // Home route is now labelled "Dashboard"
    const activeBtn = screen.getByRole('menuitem', { name: /dashboard/i });
    expect(activeBtn).toHaveAttribute('aria-current', 'page');
  });

  it('non-active items do not have aria-current', () => {
    renderSidebar(true);
    const agentsBtn = screen.getByRole('menuitem', { name: /^agents$/i });
    expect(agentsBtn).not.toHaveAttribute('aria-current', 'page');
  });

  it('collapse control has an accessible label', () => {
    renderSidebar(true);
    expect(screen.getByRole('button', { name: /collapse sidebar/i })).toBeInTheDocument();
  });

  it('expand control has an accessible label when collapsed', () => {
    renderSidebar(false);
    expect(screen.getByRole('button', { name: /expand sidebar/i })).toBeInTheDocument();
  });

  it('collapsed items have aria-label', () => {
    renderSidebar(false);
    const items = screen.getAllByRole('menuitem');
    for (const item of items) {
      const label = item.getAttribute('aria-label') ?? item.textContent;
      expect(label?.length ?? 0, 'Item missing accessible label').toBeGreaterThan(0);
    }
  });

  it('settings destination is reachable', () => {
    renderSidebar(true);
    const settings = screen.getByRole('menuitem', { name: /settings/i });
    expect(settings).toBeInTheDocument();
  });
});
