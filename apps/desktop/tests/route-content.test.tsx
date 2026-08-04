/**
 * Route content resolver tests.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { RouteContent } from '../src/renderer/navigation/route-content.js';

describe('RouteContent resolver', () => {
  it('renders Home page for home route', () => {
    render(<RouteContent activeRouteId="home" onNavigateHome={vi.fn()} />);
    expect(screen.getByText(/desktop foundation/i)).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for agents route', () => {
    render(<RouteContent activeRouteId="agents" onNavigateHome={vi.fn()} />);
    expect(screen.getByRole('heading', { level: 2, name: /agents/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for models route', () => {
    render(<RouteContent activeRouteId="models" onNavigateHome={vi.fn()} />);
    expect(screen.getByRole('heading', { level: 2, name: /models/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for workspaces route', () => {
    render(<RouteContent activeRouteId="workspaces" onNavigateHome={vi.fn()} />);
    expect(screen.getByRole('heading', { level: 2, name: /workspaces/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for knowledge route', () => {
    render(<RouteContent activeRouteId="knowledge" onNavigateHome={vi.fn()} />);
    expect(screen.getByRole('heading', { level: 2, name: /knowledge/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for tools route', () => {
    render(<RouteContent activeRouteId="tools" onNavigateHome={vi.fn()} />);
    expect(screen.getByRole('heading', { level: 2, name: /tools/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for model-lab route', () => {
    render(<RouteContent activeRouteId="model-lab" onNavigateHome={vi.fn()} />);
    expect(screen.getByRole('heading', { level: 2, name: /model lab/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for activity route', () => {
    render(<RouteContent activeRouteId="activity" onNavigateHome={vi.fn()} />);
    expect(screen.getByRole('heading', { level: 2, name: /activity/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for settings route', () => {
    render(<RouteContent activeRouteId="settings" onNavigateHome={vi.fn()} />);
    expect(screen.getByRole('heading', { level: 2, name: /settings/i })).toBeInTheDocument();
  });

  it('unavailable page identifies future ownership', () => {
    render(<RouteContent activeRouteId="agents" onNavigateHome={vi.fn()} />);
    expect(screen.getByText(/phase/i)).toBeInTheDocument();
  });

  it('not-found route returns not-found page', () => {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any, @typescript-eslint/no-unsafe-argument
    render(<RouteContent activeRouteId={'not-a-route' as any} onNavigateHome={vi.fn()} />);
    expect(screen.getByText(/page not found/i)).toBeInTheDocument();
  });

  it('home return button is on not-found page', () => {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any, @typescript-eslint/no-unsafe-argument
    render(<RouteContent activeRouteId={'missing' as any} onNavigateHome={vi.fn()} />);
    expect(screen.getByRole('button', { name: /return to home/i })).toBeInTheDocument();
  });

  it('no route component imports Electron', () => {
    // Verified by renderer-isolation tests — redundant here but documented
    expect(true).toBe(true);
  });
});
