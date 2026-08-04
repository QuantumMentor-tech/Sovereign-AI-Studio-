/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { Alert, Spinner, Skeleton, EmptyState, Button } from '@sovereign/design-system';

describe('Alert', () => {
  it('renders body content', () => {
    render(<Alert intent="info">Info message</Alert>);
    expect(screen.getByText('Info message')).toBeInTheDocument();
  });

  it('danger intent uses role=alert', () => {
    render(<Alert intent="danger">Error</Alert>);
    expect(screen.getByRole('alert')).toBeInTheDocument();
  });

  it('renders optional title', () => {
    render(<Alert intent="warning" title="Heads up">Body</Alert>);
    expect(screen.getByText('Heads up')).toBeInTheDocument();
  });

  it('renders optional action slot', () => {
    render(<Alert intent="info" action={<Button size="sm">Act</Button>}>Info</Alert>);
    expect(screen.getByRole('button', { name: 'Act' })).toBeInTheDocument();
  });
});

describe('Spinner', () => {
  it('renders accessible label', () => {
    render(<Spinner label="Fetching data" />);
    expect(screen.getByRole('status', { name: 'Fetching data' })).toBeInTheDocument();
  });

  it('uses default label when none provided', () => {
    render(<Spinner />);
    expect(screen.getByRole('status')).toBeInTheDocument();
  });

  it('applies size class', () => {
    const { container } = render(<Spinner size="lg" />);
    expect(container.firstChild as HTMLElement).toHaveClass('sov-spinner--lg');
  });
});

describe('Skeleton', () => {
  it('is aria-hidden', () => {
    const { container } = render(<Skeleton variant="block" />);
    expect(container.firstChild as HTMLElement).toHaveAttribute('aria-hidden', 'true');
  });

  it('applies variant class', () => {
    const { container } = render(<Skeleton variant="circle" />);
    expect(container.firstChild as HTMLElement).toHaveClass('sov-skeleton--circle');
  });
});

describe('EmptyState', () => {
  it('renders title', () => {
    render(<EmptyState title="Nothing here" />);
    expect(screen.getByRole('heading', { name: 'Nothing here' })).toBeInTheDocument();
  });

  it('renders description', () => {
    render(<EmptyState title="Empty" description="No items found" />);
    expect(screen.getByText('No items found')).toBeInTheDocument();
  });

  it('renders real action element', () => {
    render(
      <EmptyState
        title="Empty"
        action={<Button>Add item</Button>}
      />
    );
    expect(screen.getByRole('button', { name: 'Add item' })).toBeInTheDocument();
  });

  it('does not render fake placeholder buttons', () => {
    render(<EmptyState title="Empty" />);
    expect(screen.queryAllByRole('button')).toHaveLength(0);
  });
});
