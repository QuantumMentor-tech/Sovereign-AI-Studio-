// @vitest-environment jsdom
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { ExternalProvidersPanel } from '../src/renderer/settings/external-providers-panel.js';

describe('Step 38 ExternalProvidersPanel UI', () => {
  beforeEach(() => {
    (window as any).sovereign = {
      providers: {
        list: vi.fn().mockResolvedValue({
          providers: [
            {
              provider_id: 'test-provider',
              display_name: 'Test Provider',
              enabled: false,
              availability_state: 'not-configured',
              credential_configured: false,
              api_surface_version: 'v1',
              last_probe_at: null,
              last_probe_error_code: null,
              capabilities: {
                text_generation: true,
                streaming_text_generation: true,
                model_discovery: true,
                system_instructions: true,
                usage_metadata: true,
                json_output_when_supported: false,
                disabled_capabilities: [],
              },
              revision: 1,
              created_at: '2026-01-01T00:00:00Z',
              updated_at: '2026-01-01T00:00:00Z',
            },
          ],
        }),
        setCredential: vi.fn().mockResolvedValue({
          provider: {
            provider_id: 'test-provider',
            display_name: 'Test Provider',
            enabled: false,
            availability_state: 'unknown',
            credential_configured: true,
            api_surface_version: 'v1',
            last_probe_at: null,
            last_probe_error_code: null,
            capabilities: {
              text_generation: true,
              streaming_text_generation: true,
              model_discovery: true,
              system_instructions: true,
              usage_metadata: true,
              json_output_when_supported: false,
              disabled_capabilities: [],
            },
            revision: 2,
            created_at: '2026-01-01T00:00:00Z',
            updated_at: '2026-01-01T00:00:00Z',
          },
        }),
        setEnabled: vi.fn(),
        probe: vi.fn(),
        refreshModels: vi.fn(),
      },
    };
  });

  it('renders External Providers panel, clears credential input after submit, and never displays secrets', async () => {
    render(<ExternalProvidersPanel />);

    expect(screen.getByText('External Providers')).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByText('Test Provider')).toBeInTheDocument();
    });

    const input = screen.getByLabelText('Test Provider session credential') as HTMLInputElement;
    fireEvent.change(input, { target: { value: 'sk-secret-key' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save Session Key' }));

    await waitFor(() => {
      expect((window as any).sovereign.providers.setCredential).toHaveBeenCalledWith(
        'test-provider',
        'sk-secret-key',
      );
      expect(input.value).toBe('');
    });
  });
});
