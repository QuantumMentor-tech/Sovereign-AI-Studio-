/**
 * Backend session, prompt-template, and generation-preset HTTP client — Step 35.
 * Main-process only. node:http. 127.0.0.1 loopback. Bearer auth. Size-limited.
 */
import * as http from 'node:http';
import type {
  PromptTemplate,
  PromptTemplateCreateRequest,
  PromptTemplateListFilter,
  PromptTemplateListResponse,
  PromptTemplateUpdateRequest,
} from '../../shared/prompt-template-contracts.js';
import type {
  GenerationPreset,
  GenerationPresetCreateRequest,
  GenerationPresetListFilter,
  GenerationPresetListResponse,
  GenerationPresetUpdateRequest,
  PresetCompatibilityRequest,
  PresetCompatibilityResult,
} from '../../shared/generation-preset-contracts.js';
import type {
  ContextPlanResult,
  ContextPreviewRequest,
  GenerationSession,
  GenerationSessionCreateRequest,
  GenerationSessionListFilter,
  GenerationSessionListResponse,
  GenerationSessionUpdateRequest,
  SessionGenerateQueuedResult,
  SessionGenerateRequest,
  SessionMessageListResponse,
} from '../../shared/session-contracts.js';

const MAX_RESPONSE_BYTES = 2 * 1024 * 1024;

export interface SessionClientConfig {
  readonly port: number;
  readonly token: string;
}

function _req<T>(
  cfg: SessionClientConfig,
  method: 'GET' | 'POST' | 'PATCH',
  path: string,
  body?: object,
): Promise<T> {
  return new Promise((resolve, reject) => {
    const payload = body !== undefined ? JSON.stringify(body) : undefined;
    const headers: Record<string, string | number> = {
      Authorization: `Bearer ${cfg.token}`,
      Host: '127.0.0.1',
    };
    if (payload !== undefined) {
      headers['Content-Type'] = 'application/json';
      headers['Content-Length'] = Buffer.byteLength(payload);
    }
    const req = http.request(
      { hostname: '127.0.0.1', port: cfg.port, path, method, headers },
      (res) => {
        let data = '';
        let bytes = 0;
        res.on('data', (chunk: Buffer) => {
          bytes += chunk.length;
          if (bytes > MAX_RESPONSE_BYTES) {
            req.destroy();
            reject(new Error('response_too_large'));
            return;
          }
          data += chunk.toString('utf8');
        });
        res.on('end', () => {
          try {
            if (res.statusCode && res.statusCode >= 400) {
              reject(new Error(`error_${res.statusCode}`));
            } else {
              resolve(JSON.parse(data) as T);
            }
          } catch {
            reject(new Error('parse_error'));
          }
        });
      },
    );
    req.on('error', () => reject(new Error('request_failed')));
    const t = setTimeout(() => {
      req.destroy();
      reject(new Error('timeout'));
    }, 30_000);
    req.on('close', () => clearTimeout(t));
    if (payload !== undefined) req.write(payload);
    req.end();
  });
}

function buildQuery(params: Record<string, string | number | boolean | undefined>): string {
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== '') qs.set(k, String(v));
  }
  const s = qs.toString();
  return s ? `?${s}` : '';
}

export class BackendSessionClient {
  constructor(private readonly _cfg: SessionClientConfig) {}

  // Prompt templates
  listPromptTemplates(filter: PromptTemplateListFilter = {}) {
    const q = buildQuery({
      project_id: filter.project_id,
      workspace_id: filter.workspace_id,
      template_kind: filter.template_kind,
      include_archived: filter.include_archived,
      limit: filter.limit,
    });
    return _req<PromptTemplateListResponse>(this._cfg, 'GET', `/api/v1/prompt-templates${q}`);
  }
  createPromptTemplate(body: PromptTemplateCreateRequest) {
    return _req<PromptTemplate>(this._cfg, 'POST', '/api/v1/prompt-templates', body);
  }
  getPromptTemplate(templateId: string) {
    return _req<PromptTemplate>(this._cfg, 'GET', `/api/v1/prompt-templates/${encodeURIComponent(templateId)}`);
  }
  updatePromptTemplate(templateId: string, body: PromptTemplateUpdateRequest) {
    return _req<PromptTemplate>(this._cfg, 'PATCH', `/api/v1/prompt-templates/${encodeURIComponent(templateId)}`, body);
  }
  archivePromptTemplate(templateId: string, expectedRevision: number) {
    return _req<PromptTemplate>(this._cfg, 'POST', `/api/v1/prompt-templates/${encodeURIComponent(templateId)}/archive`, { expected_revision: expectedRevision });
  }
  restorePromptTemplate(templateId: string, expectedRevision: number) {
    return _req<PromptTemplate>(this._cfg, 'POST', `/api/v1/prompt-templates/${encodeURIComponent(templateId)}/restore`, { expected_revision: expectedRevision });
  }

  // Generation presets
  listPresets(filter: GenerationPresetListFilter = {}) {
    const q = buildQuery({
      project_id: filter.project_id,
      workspace_id: filter.workspace_id,
      include_archived: filter.include_archived,
      limit: filter.limit,
    });
    return _req<GenerationPresetListResponse>(this._cfg, 'GET', `/api/v1/generation-presets${q}`);
  }
  createPreset(body: GenerationPresetCreateRequest) {
    return _req<GenerationPreset>(this._cfg, 'POST', '/api/v1/generation-presets', body);
  }
  getPreset(presetId: string) {
    return _req<GenerationPreset>(this._cfg, 'GET', `/api/v1/generation-presets/${encodeURIComponent(presetId)}`);
  }
  updatePreset(presetId: string, body: GenerationPresetUpdateRequest) {
    return _req<GenerationPreset>(this._cfg, 'PATCH', `/api/v1/generation-presets/${encodeURIComponent(presetId)}`, body);
  }
  archivePreset(presetId: string, expectedRevision: number) {
    return _req<GenerationPreset>(this._cfg, 'POST', `/api/v1/generation-presets/${encodeURIComponent(presetId)}/archive`, { expected_revision: expectedRevision });
  }
  restorePreset(presetId: string, expectedRevision: number) {
    return _req<GenerationPreset>(this._cfg, 'POST', `/api/v1/generation-presets/${encodeURIComponent(presetId)}/restore`, { expected_revision: expectedRevision });
  }
  checkPresetCompatibility(presetId: string, body: PresetCompatibilityRequest) {
    return _req<PresetCompatibilityResult>(this._cfg, 'POST', `/api/v1/generation-presets/${encodeURIComponent(presetId)}/compatibility`, body);
  }

  // Sessions
  listSessions(filter: GenerationSessionListFilter = {}) {
    const q = buildQuery({
      project_id: filter.project_id,
      workspace_id: filter.workspace_id,
      model_id: filter.model_id,
      search: filter.search,
      include_archived: filter.include_archived,
      limit: filter.limit,
    });
    return _req<GenerationSessionListResponse>(this._cfg, 'GET', `/api/v1/generation-sessions${q}`);
  }
  createSession(body: GenerationSessionCreateRequest) {
    return _req<GenerationSession>(this._cfg, 'POST', '/api/v1/generation-sessions', body);
  }
  getSession(sessionId: string) {
    return _req<GenerationSession>(this._cfg, 'GET', `/api/v1/generation-sessions/${encodeURIComponent(sessionId)}`);
  }
  updateSession(sessionId: string, body: GenerationSessionUpdateRequest) {
    return _req<GenerationSession>(this._cfg, 'PATCH', `/api/v1/generation-sessions/${encodeURIComponent(sessionId)}`, body);
  }
  archiveSession(sessionId: string, expectedRevision: number) {
    return _req<GenerationSession>(this._cfg, 'POST', `/api/v1/generation-sessions/${encodeURIComponent(sessionId)}/archive`, { expected_revision: expectedRevision });
  }
  restoreSession(sessionId: string, expectedRevision: number) {
    return _req<GenerationSession>(this._cfg, 'POST', `/api/v1/generation-sessions/${encodeURIComponent(sessionId)}/restore`, { expected_revision: expectedRevision });
  }
  listMessages(sessionId: string, limit = 500) {
    return _req<SessionMessageListResponse>(
      this._cfg,
      'GET',
      `/api/v1/generation-sessions/${encodeURIComponent(sessionId)}/messages?limit=${limit}`,
    );
  }
  previewContext(sessionId: string, body: ContextPreviewRequest) {
    return _req<ContextPlanResult>(
      this._cfg,
      'POST',
      `/api/v1/generation-sessions/${encodeURIComponent(sessionId)}/context-preview`,
      body,
    );
  }
  generateResponse(sessionId: string, body: SessionGenerateRequest) {
    return _req<SessionGenerateQueuedResult>(
      this._cfg,
      'POST',
      `/api/v1/generation-sessions/${encodeURIComponent(sessionId)}/generate`,
      body,
    );
  }
}
