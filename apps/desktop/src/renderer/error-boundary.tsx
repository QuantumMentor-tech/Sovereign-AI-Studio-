import { Component, type ErrorInfo, type ReactNode } from 'react';

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
  message: string;
}

/**
 * Top-level error boundary for the renderer.
 * Catches rendering errors and shows a safe local fallback.
 * Does not expose stack traces to users in production.
 * Does not send error reports externally.
 */
export class ErrorBoundary extends Component<Props, State> {
  public override state: State = {
    hasError: false,
    message: '',
  };

  public static getDerivedStateFromError(error: unknown): State {
    const message =
      error instanceof Error ? error.message : 'An unexpected error occurred.';
    return { hasError: true, message };
  }

  public override componentDidCatch(error: unknown, info: ErrorInfo): void {
    if (process.env['NODE_ENV'] !== 'production') {
      console.error('[ErrorBoundary] Renderer error:', error, info.componentStack);
    }
  }

  private handleReload = (): void => {
    this.setState({ hasError: false, message: '' });
  };

  public override render(): ReactNode {
    if (this.state.hasError) {
      return (
        <div
          role="alert"
          aria-live="assertive"
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            height: '100vh',
            gap: '16px',
            padding: '32px',
            background: 'var(--color-bg)',
            color: 'var(--color-text-primary)',
            fontFamily: 'system-ui, sans-serif',
          }}
        >
          <h1 style={{ color: 'var(--color-error)', fontSize: '1.25rem' }}>
            Application Error
          </h1>
          <p style={{ color: 'var(--color-text-secondary)', maxWidth: '480px', textAlign: 'center' }}>
            Something went wrong in the renderer. This is likely a development issue.
          </p>
          <button
            onClick={this.handleReload}
            style={{
              padding: '8px 20px',
              background: 'var(--color-accent)',
              color: '#fff',
              border: 'none',
              borderRadius: 'var(--radius-sm)',
              cursor: 'pointer',
              fontSize: '0.875rem',
            }}
          >
            Try Again
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}
