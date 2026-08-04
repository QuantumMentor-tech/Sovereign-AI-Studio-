/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { Tabs } from '@sovereign/design-system';

const items = [
  { id: 'tab1', label: 'First', content: <span>Panel 1</span> },
  { id: 'tab2', label: 'Second', content: <span>Panel 2</span> },
  { id: 'tab3', label: 'Third', content: <span>Panel 3</span>, disabled: true },
];

describe('Tabs', () => {
  it('renders tablist role', () => {
    render(<Tabs items={items} />);
    expect(screen.getByRole('tablist')).toBeInTheDocument();
  });

  it('renders all tabs', () => {
    render(<Tabs items={items} />);
    expect(screen.getAllByRole('tab')).toHaveLength(3);
  });

  it('first tab is selected by default', () => {
    render(<Tabs items={items} />);
    expect(screen.getByRole('tab', { name: 'First' })).toHaveAttribute('aria-selected', 'true');
  });

  it('shows first panel content by default', () => {
    render(<Tabs items={items} />);
    expect(screen.getByText('Panel 1')).toBeInTheDocument();
  });

  it('clicking a tab activates it', () => {
    render(<Tabs items={items} />);
    fireEvent.click(screen.getByRole('tab', { name: 'Second' }));
    expect(screen.getByRole('tab', { name: 'Second' })).toHaveAttribute('aria-selected', 'true');
  });

  it('calls onChange callback', () => {
    const onChange = vi.fn();
    render(<Tabs items={items} onChange={onChange} />);
    fireEvent.click(screen.getByRole('tab', { name: 'Second' }));
    expect(onChange).toHaveBeenCalledWith('tab2');
  });

  it('disabled tab has disabled attribute', () => {
    render(<Tabs items={items} />);
    expect(screen.getByRole('tab', { name: 'Third' })).toBeDisabled();
  });

  it('each tab has aria-controls pointing to a panel', () => {
    render(<Tabs items={items} />);
    const tabs = screen.getAllByRole('tab');
    for (const tab of tabs) {
      expect(tab).toHaveAttribute('aria-controls');
    }
  });

  it('each panel has aria-labelledby', () => {
    render(<Tabs items={items} />);
    const panels = screen.getAllByRole('tabpanel', { hidden: true });
    for (const panel of panels) {
      expect(panel).toHaveAttribute('aria-labelledby');
    }
  });

  it('arrow right moves to next tab', () => {
    render(<Tabs items={items} />);
    const firstTab = screen.getByRole('tab', { name: 'First' });
    firstTab.focus();
    fireEvent.keyDown(firstTab, { key: 'ArrowRight' });
    expect(screen.getByRole('tab', { name: 'Second' })).toHaveAttribute('aria-selected', 'true');
  });
});
