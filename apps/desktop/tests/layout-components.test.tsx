/**
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { Stack, Inline, Divider } from '@sovereign/design-system';

describe('Stack', () => {
  it('renders children', () => {
    render(<Stack><span>A</span><span>B</span></Stack>);
    expect(screen.getByText('A')).toBeInTheDocument();
    expect(screen.getByText('B')).toBeInTheDocument();
  });

  it('applies sov-stack class', () => {
    render(<Stack><span>x</span></Stack>);
    const el = screen.getByText('x').parentElement;
    expect(el?.className).toContain('sov-stack');
  });

  it('accepts custom className', () => {
    render(<Stack className="my-custom"><span>x</span></Stack>);
    expect(screen.getByText('x').parentElement?.className).toContain('my-custom');
  });
});

describe('Inline', () => {
  it('renders children', () => {
    render(<Inline><span>A</span><span>B</span></Inline>);
    expect(screen.getByText('A')).toBeInTheDocument();
  });

  it('applies sov-inline class', () => {
    render(<Inline><span>x</span></Inline>);
    expect(screen.getByText('x').parentElement?.className).toContain('sov-inline');
  });
});

describe('Divider', () => {
  it('renders a separator', () => {
    render(<Divider />);
    expect(screen.getByRole('separator')).toBeInTheDocument();
  });

  it('sets horizontal orientation by default', () => {
    render(<Divider />);
    expect(screen.getByRole('separator')).toHaveAttribute('aria-orientation', 'horizontal');
  });

  it('sets vertical orientation', () => {
    render(<Divider orientation="vertical" />);
    expect(screen.getByRole('separator')).toHaveAttribute('aria-orientation', 'vertical');
  });

  it('renders as decorative when decorative=true', () => {
    render(<Divider decorative />);
    expect(screen.getByRole('none')).toBeInTheDocument();
  });
});
