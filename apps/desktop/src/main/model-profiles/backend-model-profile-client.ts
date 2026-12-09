/**
 * Backend model profile client — Step 34.
 * Main-process only. node:http. Bearer auth. Size-limited.
 * No prompt fields. No executable paths.
 */
import * as http from 'node:http';
import type {
  ModelFamily, ModelVariant, ModelProfile,
  ModelFamilyCreateRequest, ModelFamilyUpdateRequest, ModelVariantUpdateRequest,
  ProfileCreateRequest, ProfileUpdateRequest, ProfileCompatibilityResult,
  ProfileDefaultResult, ProfileRecommendation, ProfileStatusResult,
  ProfileTestQueuedResult, MemoryEstimate, VariantAssignmentResult,
} from '../../shared/model-profile-contracts.js';

const MAX_RESPONSE_BYTES = 1 * 1024 * 1024;

export interface ProfileClientConfig {
  port: number;
  token: string;
}

function _req<T>(cfg: ProfileClientConfig, method: 'GET' | 'POST' | 'PUT' | 'PATCH',
                 path: string, body?: object): Promise<T> {
  return new Promise((resolve, reject) => {
    const payload = body ? JSON.stringify(body) : undefined;
    const headers: Record<string, string | number> = {
      Authorization: `Bearer ${cfg.token}`, Host: '127.0.0.1',
    };
    if (payload) { headers['Content-Type'] = 'application/json'; headers['Content-Length'] = Buffer.byteLength(payload); }
    const req = http.request({ hostname: '127.0.0.1', port: cfg.port, path, method, headers }, (res) => {
      let data = ''; let bytes = 0;
      res.on('data', (chunk: Buffer) => {
        bytes += chunk.length;
        if (bytes > MAX_RESPONSE_BYTES) { req.destroy(); reject(new Error('response_too_large')); return; }
        data += chunk.toString();
      });
      res.on('end', () => {
        try { if (res.statusCode && res.statusCode >= 400) reject(new Error(`error_${res.statusCode}`));
              else resolve(JSON.parse(data) as T); } catch { reject(new Error('parse_error')); }
      });
    });
    req.on('error', () => reject(new Error('request_failed')));
    const t = setTimeout(() => { req.destroy(); reject(new Error('timeout')); }, 30_000);
    req.on('close', () => clearTimeout(t));
    if (payload) req.write(payload);
    req.end();
  });
}

export class BackendModelProfileClient {
  constructor(private readonly _cfg: ProfileClientConfig) {}

  listProfiles(modelId: string, includeArchived = false) { return _req<ModelProfile[]>(this._cfg, 'GET', `/api/v1/models/${encodeURIComponent(modelId)}/profiles?include_archived=${includeArchived}`); }
  createProfile(modelId: string, body: ProfileCreateRequest) { return _req<ModelProfile>(this._cfg, 'POST', `/api/v1/models/${encodeURIComponent(modelId)}/profiles`, body); }
  getProfile(profileId: string) { return _req<ModelProfile>(this._cfg, 'GET', `/api/v1/model-profiles/${encodeURIComponent(profileId)}`); }
  updateProfile(profileId: string, body: ProfileUpdateRequest) { return _req<ModelProfile>(this._cfg, 'PATCH', `/api/v1/model-profiles/${encodeURIComponent(profileId)}`, body); }
  duplicateProfile(profileId: string, newName: string) { return _req<ModelProfile>(this._cfg, 'POST', `/api/v1/model-profiles/${encodeURIComponent(profileId)}/duplicate`, { new_name: newName }); }
  archiveProfile(profileId: string) { return _req<ProfileStatusResult>(this._cfg, 'POST', `/api/v1/model-profiles/${encodeURIComponent(profileId)}/archive`); }
  restoreProfile(profileId: string) { return _req<ProfileStatusResult>(this._cfg, 'POST', `/api/v1/model-profiles/${encodeURIComponent(profileId)}/restore`); }
  setDefault(profileId: string, expectedRevision: number) { return _req<ProfileDefaultResult>(this._cfg, 'POST', `/api/v1/model-profiles/${encodeURIComponent(profileId)}/set-default`, { expected_revision: expectedRevision }); }
  getCompatibility(profileId: string) { return _req<ProfileCompatibilityResult>(this._cfg, 'GET', `/api/v1/model-profiles/${encodeURIComponent(profileId)}/compatibility`); }
  recommend(modelId: string) { return _req<ProfileRecommendation>(this._cfg, 'POST', `/api/v1/models/${encodeURIComponent(modelId)}/profile-recommendations`); }
  testProfile(profileId: string) { return _req<ProfileTestQueuedResult>(this._cfg, 'POST', `/api/v1/model-profiles/${encodeURIComponent(profileId)}/test`); }
  getVariant(modelId: string) { return _req<ModelVariant>(this._cfg, 'GET', `/api/v1/models/${encodeURIComponent(modelId)}/variant`); }
  updateVariant(modelId: string, body: ModelVariantUpdateRequest) { return _req<ModelVariant>(this._cfg, 'PUT', `/api/v1/models/${encodeURIComponent(modelId)}/variant`, body); }
  listFamilies(projectId: string) { return _req<ModelFamily[]>(this._cfg, 'GET', `/api/v1/model-families?project_id=${encodeURIComponent(projectId)}`); }
  createFamily(body: ModelFamilyCreateRequest) { return _req<ModelFamily>(this._cfg, 'POST', '/api/v1/model-families', body); }
  getFamily(familyId: string) { return _req<ModelFamily>(this._cfg, 'GET', `/api/v1/model-families/${encodeURIComponent(familyId)}`); }
  updateFamily(familyId: string, body: ModelFamilyUpdateRequest) { return _req<ModelFamily>(this._cfg, 'PATCH', `/api/v1/model-families/${encodeURIComponent(familyId)}`, body); }
  assignVariant(familyId: string, modelId: string) { return _req<VariantAssignmentResult>(this._cfg, 'POST', `/api/v1/model-families/${encodeURIComponent(familyId)}/assign-variant`, { model_id: modelId }); }
  getMemoryEstimate(modelId: string, contextSize: number) { return _req<MemoryEstimate>(this._cfg, 'GET', `/api/v1/models/${encodeURIComponent(modelId)}/memory-estimate?context_size=${contextSize}`); }
}
