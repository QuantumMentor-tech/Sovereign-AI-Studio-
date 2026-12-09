import { describe, expect, it } from 'vitest';
import { SessionIpcChannels } from '../src/shared/session-ipc-channels.js';
import { PROMPT_TEMPLATE_LIMITS } from '../src/shared/prompt-template-contracts.js';
import { GENERATION_PRESET_LIMITS } from '../src/shared/generation-preset-contracts.js';
import { LOCAL_PERSISTENCE_NOTICE_TEXT, SESSION_LIMITS } from '../src/shared/session-contracts.js';

describe('Step 35 shared contracts', () => {
  it('defines 22 unique session/template/preset IPC channels', () => {
    const values = Object.values(SessionIpcChannels);
    expect(values).toHaveLength(22);
    expect(new Set(values).size).toBe(22);
  });

  it('enforces prompt template, preset, and session hard limits', () => {
    expect(PROMPT_TEMPLATE_LIMITS.CONTENT_MAX).toBe(16_000);
    expect(GENERATION_PRESET_LIMITS.MAX_NEW_TOKENS_MAX).toBe(2_048);
    expect(GENERATION_PRESET_LIMITS.STOP_SEQUENCES_MAX).toBe(8);
    expect(SESSION_LIMITS.MESSAGE_CONTENT_MAX).toBe(32_000);
    expect(SESSION_LIMITS.MAX_PERSISTED_MESSAGES).toBe(500);
  });

  it('includes explicit local-persistence privacy notice text', () => {
    expect(LOCAL_PERSISTENCE_NOTICE_TEXT).toContain('stored locally in the Sovereign database');
    expect(LOCAL_PERSISTENCE_NOTICE_TEXT).toContain('not sent to external providers');
  });
});
