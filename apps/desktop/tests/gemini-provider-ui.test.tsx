// @vitest-environment jsdom
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { ExternalProvidersPanel } from '../src/renderer/settings/external-providers-panel.js';

describe('Step 41 Google Gemini Settings UI', () => {
  beforeEach(() => {
    (window as any).sovereign = {
      providers: {
        list: vi.fn().mockResolvedValue({
          providers: [
            {
              provider_id: 'google-gemini',
              display_name: 'Google Gemini',
              enabled: false,
              availability_state: 'not-configured',
              credential_configured: false,
              api_surface_version: 'v1beta',
              last_probe_at: null,
              last_probe_error_code: null,
              capabilities: {
                text_generation: true,
                streaming_text_generation: true,
                model_discovery: true,
                system_instructions: true,
                usage_metadata: true,
                json_output_when_supported: true,
                disabled_capabilities: ['image_generation', 'tool_calling'],
              },
              revision: 1,
              created_at: '2026-01-01T00:00:00Z',
              updated_at: '2026-01-01T00:00:00Z',
            },
          ],
        }),
        setCredential: vi.fn().mockResolvedValue({
          provider: {
            provider_id: 'google-gemini',
            display_name: 'Google Gemini',
            enabled: false,
            availability_state: 'unknown',
            credential_configured: true,
            api_surface_version: 'v1beta',
            last_probe_at: null,
            last_probe_error_code: null,
            capabilities: {
              text_generation: true,
              streaming_text_generation: true,
              model_discovery: true,
              system_instructions: true,
              usage_metadata: true,
              json_output_when_supported: true,
              disabled_capabilities: ['image_generation', 'tool_calling'],
            },
            revision: 2,
            created_at: '2026-01-01T00:00:00Z',
            updated_at: '2026-01-01T00:00:00Z',
          },
        }),
        setEnabled: vi.fn(),
        probe: vi.fn().mockResolvedValue({
          probe: {
            provider_id: 'google-gemini',
            availability_state: 'available',
            api_surface_version: 'v1beta',
            error_category: null,
            safe_message: null,
            probed_at: '2026-01-01T00:00:00Z',
          },
        }),
        refreshModels: vi.fn().mockResolvedValue({
          models: [
            {
              provider_id: 'google-gemini',
              provider_model_id: 'gemini-test-flash',
              display_name: 'Gemini Test Flash',
              description: null,
              input_token_limit: 1000000,
              output_token_limit: 8192,
              supported_generation_modes: ['generateContent', 'streamGenerateContent'],
              streaming_supported: true,
              system_instruction_supported: true,
              json_output_supported: true,
              status: 'active',
              catalog_revision: 1,
              discovered_at: '2026-01-01T00:00:00Z',
            },
          ],
        }),
      },
    };
  });

  it('renders Google Gemini card, external-data warning, clears credential, and refreshes models', async () => {
    render(<ExternalProvidersPanel />);

    await waitFor(() => {
      expect(screen.getByText('Google Gemini')).toBeInTheDocument();
    });

    expect(
      screen.getByText(/This request will send the selected prompt and context to Google Gemini/i),
    ).toBeInTheDocument();

    const input = screen.getByLabelText('Google Gemini session credential') as HTMLInputElement;
    fireEvent.change(input, { target: { value: 'AIza-session-secret' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save Session Key' }));

    await waitFor(() => {
      expect((window as any).sovereign.providers.setCredential).toHaveBeenCalledWith(
        'google-gemini',
        'AIza-session-secret',
      );
      expect(input.value).toBe('');
    });

    fireEvent.click(screen.getByRole('button', { name: 'Test Connection' }));
    await waitFor(() => {
      expect((window as any).sovereign.providers.probe).toHaveBeenCalledWith('google-gemini');
    });

    fireEvent.click(screen.getByRole('button', { name: 'Refresh Models' }));
    await waitFor(() => {
      expect(screen.getByText(/gemini-test-flash/i)).toBeInTheDocument();
    });
  });
});
