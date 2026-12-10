// @vitest-environment jsdom
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { validateHttpsBaseUrl, validateCompatibleCreate } from '../src/main/providers/compatible-provider-validation.js';
import { ExternalProvidersPanel } from '../src/renderer/settings/external-providers-panel.js';

describe('Step 42 DeepSeek and Compatible Providers IPC & UI', () => {
  it('enforces HTTPS-only base URLs without userinfo, query, paths, localhost, or numeric IPs', () => {
    expect(validateHttpsBaseUrl('https://provider.example.com/')).toBe('https://provider.example.com');
    expect(validateHttpsBaseUrl('http://provider.example.com')).toBeNull();
    expect(validateHttpsBaseUrl('https://localhost')).toBeNull();
    expect(validateHttpsBaseUrl('https://127.0.0.1')).toBeNull();
    expect(validateHttpsBaseUrl('https://user@provider.example.com')).toBeNull();
    expect(validateHttpsBaseUrl('https://provider.example.com/v1')).toBeNull();
    expect(validateCompatibleCreate({ display_name: 'Valid', base_url: 'https://api.example.com' })).toEqual({
      display_name: 'Valid',
      base_url: 'https://api.example.com',
    });
  });

  it('renders DeepSeek reasoning-privacy notice and Compatible Providers manager without Show Chain of Thought', async () => {
    (window as any).sovereign = {
      providers: {
        list: vi.fn().mockResolvedValue({
          providers: [
            {
              provider_id: 'deepseek',
              display_name: 'DeepSeek',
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
                json_output_when_supported: true,
                disabled_capabilities: [],
              },
              revision: 1,
              created_at: '2026-01-01T00:00:00Z',
              updated_at: '2026-01-01T00:00:00Z',
            },
          ],
        }),
      },
      compatibleProviders: {
        list: vi.fn().mockResolvedValue({ compatible_providers: [] }),
        create: vi.fn().mockResolvedValue({
          compatible_provider: {
            compatible_provider_id: 'cp-1',
            display_name: 'My Compat',
            base_url: 'https://provider.example.com',
            hostname: 'provider.example.com',
            enabled: false,
            credential_configured: false,
            availability_state: 'not-configured',
            last_probe_at: null,
            last_probe_error_code: null,
            status: 'active',
            revision: 1,
            created_at: '2026-01-01T00:00:00Z',
            updated_at: '2026-01-01T00:00:00Z',
            archived_at: null,
            allowlist: [],
          },
        }),
      },
    };

    render(<ExternalProvidersPanel />);
    await waitFor(() => {
      expect(screen.getByText('DeepSeek')).toBeInTheDocument();
    });
    expect(screen.getByText(/raw reasoning text is never displayed or stored/i)).toBeInTheDocument();
    expect(screen.queryByText(/Show Chain of Thought/i)).not.toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Compatible provider display name'), { target: { value: 'My Compat' } });
    fireEvent.change(screen.getByLabelText('Compatible provider HTTPS base URL'), { target: { value: 'https://provider.example.com' } });
    fireEvent.click(screen.getByRole('button', { name: 'Add Compatible Provider' }));

    await waitFor(() => {
      expect((window as any).sovereign.compatibleProviders.create).toHaveBeenCalledWith({
        display_name: 'My Compat',
        base_url: 'https://provider.example.com',
      });
    });
  });
});
