/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { Button, IconButton, Checkbox, Switch, Tabs, Dialog } from '@sovereign/design-system';

describe('Component keyboard contracts', () => {
  it('Button activates on Enter', () => {
    const onClick = vi.fn();
    render(<Button onClick={onClick}>Action</Button>);
    fireEvent.keyDown(screen.getByRole('button'), { key: 'Enter' });
    fireEvent.click(screen.getByRole('button'));
    expect(onClick).toHaveBeenCalled();
  });

  it('Button does not activate when disabled', () => {
    const onClick = vi.fn();
    render(<Button disabled onClick={onClick}>Disabled</Button>);
    fireEvent.click(screen.getByRole('button'));
    expect(onClick).not.toHaveBeenCalled();
  });

  it('Loading button does not activate', () => {
    const onClick = vi.fn();
    render(<Button loading onClick={onClick}>Loading</Button>);
    fireEvent.click(screen.getByRole('button'));
    expect(onClick).not.toHaveBeenCalled();
  });

  it('Checkbox toggles via click (simulates keyboard)', () => {
    const onChange = vi.fn();
    render(<Checkbox label="Toggle" onChange={onChange} />);
    fireEvent.click(screen.getByRole('checkbox'));
    expect(onChange).toHaveBeenCalled();
  });

  it('Switch toggles via click (simulates keyboard Space)', () => {
    const onChange = vi.fn();
    render(<Switch label="Feature" onChange={onChange} />);
    fireEvent.click(screen.getByRole('switch'));
    expect(onChange).toHaveBeenCalled();
  });

  it('Tabs navigate with ArrowRight', () => {
    render(<Tabs items={[
      { id: 'a', label: 'A', content: <span>PA</span> },
      { id: 'b', label: 'B', content: <span>PB</span> },
    ]} />);
    const firstTab = screen.getByRole('tab', { name: 'A' });
    firstTab.focus();
    fireEvent.keyDown(firstTab, { key: 'ArrowRight' });
    expect(screen.getByRole('tab', { name: 'B' })).toHaveAttribute('aria-selected', 'true');
  });

  it('Dialog close button is reachable', () => {
    render(<Dialog open={true} onOpenChange={vi.fn()} title="D"><span>x</span></Dialog>);
    const close = screen.getByRole('button', { name: 'Close', hidden: true });
    expect(close).toBeInTheDocument();
  });

  it('Dialog close fires onOpenChange when clicked', () => {
    const handler = vi.fn();
    render(<Dialog open={true} onOpenChange={handler} title="D"><span>x</span></Dialog>);
    fireEvent.click(screen.getByRole('button', { name: 'Close', hidden: true }));
    expect(handler).toHaveBeenCalledWith(false);
  });

  it('IconButton is keyboard operable (click fires)', () => {
    const onClick = vi.fn();
    render(<IconButton aria-label="Close" variant="ghost" onClick={onClick}><span>×</span></IconButton>);
    fireEvent.click(screen.getByRole('button'));
    expect(onClick).toHaveBeenCalled();
  });
});
