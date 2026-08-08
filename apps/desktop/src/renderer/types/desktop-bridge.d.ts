/**
 * Type declarations for the preload bridge exposed on window.sovereign.
 * Renderer-side only — must NOT import Electron.
 * Step 23: added backend, tasks, jobs (cancel, onEvent).
 */

import type { AppRuntimeInfo } from '../../shared/contracts/app-runtime-info.js';
import type {
  BackendStatusSnapshot,
  BackendRestartResult,
} from '../../shared/backend-contracts.js';
import type {
  TaskCatalogResponse,
  JobSnapshot,
  JobSubmitRequest,
  JobListQuery,
  JobListResponse,
} from '../../shared/task-contracts.js';
import type { JobEventEnvelope } from '../../shared/job-event-contracts.js';
import type { HealthSnapshot } from '../../shared/health-contracts.js';
import type { ProfileSnapshot, ProfileUpdateRequest } from '../../shared/profile-contracts.js';
import type { PreferencesSnapshot, PreferencesPatchRequest } from '../../shared/preferences-contracts.js';

interface SovereignDesktopBridge {
  readonly getAppRuntimeInfo: () => Promise<AppRuntimeInfo>;
}

interface SovereignBackendBridge {
  readonly getStatus: () => Promise<BackendStatusSnapshot>;
  readonly restart: () => Promise<BackendRestartResult>;
  readonly onStatusChanged: (listener: (status: BackendStatusSnapshot) => void) => () => void;
}

interface SovereignTasksBridge {
  readonly getCatalog: () => Promise<TaskCatalogResponse>;
}

interface SovereignJobsBridge {
  readonly submit: (request: JobSubmitRequest) => Promise<JobSnapshot>;
  readonly get: (jobId: string) => Promise<JobSnapshot | null>;
  readonly list: (query: JobListQuery) => Promise<JobListResponse>;
  readonly cancel: (jobId: string) => Promise<JobSnapshot>;
  readonly onEvent: (listener: (event: JobEventEnvelope) => void) => () => void;
}

interface SovereignHealthBridge {
  readonly get: () => Promise<HealthSnapshot>;
  readonly refresh: () => Promise<HealthSnapshot>;
  readonly onChanged: (listener: (snap: HealthSnapshot) => void) => () => void;
}

interface SovereignProfileBridge {
  readonly get: () => Promise<ProfileSnapshot>;
  readonly update: (request: ProfileUpdateRequest) => Promise<{ snapshot: ProfileSnapshot; conflict: boolean }>;
}

interface SovereignPreferencesBridge {
  readonly get: () => Promise<PreferencesSnapshot>;
  readonly update: (request: PreferencesPatchRequest) => Promise<{ snapshot: PreferencesSnapshot; conflict: boolean }>;
}

interface SovereignBridge {
  readonly desktop: SovereignDesktopBridge;
  readonly backend?: SovereignBackendBridge;
  readonly tasks?: SovereignTasksBridge;
  readonly jobs?: SovereignJobsBridge;
  readonly health?: SovereignHealthBridge;
  readonly profile?: SovereignProfileBridge;
  readonly preferences?: SovereignPreferencesBridge;
}

declare global {
  interface Window {
    readonly sovereign: SovereignBridge;
  }
}

export {};
