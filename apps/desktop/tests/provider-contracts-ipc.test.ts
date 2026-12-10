import { describe, expect, it } from 'vitest';
import { ProviderIpcChannels } from '../src/shared/provider-ipc-channels.js';
import {
  validateCredentialInput,
  validateGenerateRequest,
  validateProviderId,
} from '../src/main/providers/provider-validation.js';

describe('Step 38 Provider Contracts and IPC Validation', () => {
  it('defines all 9 typed provider IPC channels', () => {
    expect(Object.keys(ProviderIpcChannels)).toHaveLength(9);
    expect(ProviderIpcChannels.LIST).toBe('sovereign:providers:list');
    expect(ProviderIpcChannels.GENERATE).toBe('sovereign:providers:generate');
  });

  it('validates provider IDs and credentials safely', () => {
    expect(validateProviderId('google-gemini')).toBe('google-gemini');
    expect(validateProviderId('../bad')).toBeNull();
    expect(validateCredentialInput('sk-test-123')).toBe('sk-test-123');
    expect(validateCredentialInput('')).toBeNull();
    expect(validateCredentialInput('bad\nkey')).toBeUndefined();
  });

  it('requires explicit_user_confirmed=true and text-only messages', () => {
    expect(
      validateGenerateRequest({
        model_id: 'm1',
        messages: [{ role: 'user', content: 'hi' }],
        explicit_user_confirmed: false,
      }),
    ).toBeNull();

    expect(
      validateGenerateRequest({
        model_id: 'm1',
        messages: [{ role: 'tool', content: 'hi' }],
        explicit_user_confirmed: true,
      }),
    ).toBeNull();

    expect(
      validateGenerateRequest({
        model_id: 'm1',
        messages: [{ role: 'user', content: 'hi' }],
        explicit_user_confirmed: true,
      }),
    ).toMatchObject({ model_id: 'm1', explicit_user_confirmed: true });
  });
});
