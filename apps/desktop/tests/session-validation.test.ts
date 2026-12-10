import { describe, expect, it } from 'vitest';
import {
  validateContextPreviewRequest,
  validatePresetCreate,
  validatePromptTemplateCreate,
  validateSessionCreate,
  validateSessionGenerateRequest,
} from '../src/main/sessions/session-validation.js';

describe('Step 35 main-process payload validation', () => {
  it('accepts valid prompt template and rejects NUL/control chars', () => {
    expect(validatePromptTemplateCreate({
      project_id: 'proj-1',
      name: 'Reviewer',
      template_kind: 'system',
      content: 'Review code carefully.',
    })).not.toBeNull();

    expect(validatePromptTemplateCreate({
      project_id: 'proj-1',
      name: 'Bad',
      template_kind: 'system',
      content: 'bad\x00text',
    })).toBeNull();
  });

  it('enforces generation preset bounds', () => {
    expect(validatePresetCreate({
      project_id: 'proj-1',
      name: 'Balanced',
      temperature: 0.7,
      top_p: 0.9,
      top_k: 40,
      repetition_penalty: 1.1,
      maximum_new_tokens: 512,
      stop_sequences: ['END'],
    })).not.toBeNull();

    expect(validatePresetCreate({
      project_id: 'proj-1',
      name: 'Invalid',
      temperature: 3.0,
      top_p: 0.9,
      top_k: 40,
      repetition_penalty: 1.1,
      maximum_new_tokens: 512,
    })).toBeNull();
  });

  it('validates session creation, context preview, and generation requests', () => {
    expect(validateSessionCreate({
      project_id: 'proj-1',
      model_id: 'm1',
      model_profile_id: 'p1',
      title: 'Local Chat',
      context_strategy: 'automatic-window',
    })).not.toBeNull();

    expect(validateContextPreviewRequest({
      draft_content: 'Hello',
      context_strategy: 'recent-messages',
      recent_message_count: 5,
    })).not.toBeNull();

    expect(validateSessionGenerateRequest({ content: '   ' })).toBeNull();
    expect(validateSessionGenerateRequest({ content: 'Explain this.' })).not.toBeNull();
  });
});
