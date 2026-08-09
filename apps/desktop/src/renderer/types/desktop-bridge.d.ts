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
import type { ProjectListResponse, ProjectSnapshot, ProjectCreateRequest, ProjectUpdateRequest } from '../../shared/project-contracts.js';
import type { WorkspaceListResponse, WorkspaceSnapshot, WorkspaceCreateRequest, WorkspaceUpdateRequest, WorkspaceSelectionSnapshot, WorkspaceSelectionRequest } from '../../shared/workspace-contracts.js';

interface SovereignDesktopBridge { readonly getAppRuntimeInfo: () => Promise<AppRuntimeInfo>; }
interface SovereignBackendBridge {
  readonly getStatus: () => Promise<BackendStatusSnapshot>;
  readonly restart: () => Promise<BackendRestartResult>;
  readonly onStatusChanged: (listener: (status: BackendStatusSnapshot) => void) => () => void;
}
interface SovereignTasksBridge { readonly getCatalog: () => Promise<TaskCatalogResponse>; }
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
interface SovereignProjectsBridge {
  readonly list: (opts?: { status?: string; q?: string; limit?: number }) => Promise<ProjectListResponse>;
  readonly create: (req: ProjectCreateRequest) => Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>;
  readonly get: (projectId: string) => Promise<ProjectSnapshot | null>;
  readonly update: (projectId: string, req: ProjectUpdateRequest) => Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>;
  readonly archive: (projectId: string, expected_revision: number) => Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>;
  readonly restore: (projectId: string, expected_revision: number) => Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>;
}
interface SovereignWorkspacesBridge {
  readonly list: (projectId: string, opts?: { status?: string; q?: string; limit?: number }) => Promise<WorkspaceListResponse>;
  readonly create: (projectId: string, req: WorkspaceCreateRequest) => Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>;
  readonly get: (workspaceId: string) => Promise<WorkspaceSnapshot | null>;
  readonly update: (workspaceId: string, req: WorkspaceUpdateRequest) => Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>;
  readonly archive: (workspaceId: string, expected_revision: number) => Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>;
  readonly restore: (workspaceId: string, expected_revision: number) => Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>;
  readonly getSelection: () => Promise<WorkspaceSelectionSnapshot>;
  readonly setSelection: (req: WorkspaceSelectionRequest) => Promise<{ snapshot: WorkspaceSelectionSnapshot; conflict: boolean }>;
}
interface SovereignBridge {
  readonly desktop: SovereignDesktopBridge;
  readonly backend?: SovereignBackendBridge;
  readonly tasks?: SovereignTasksBridge;
  readonly jobs?: SovereignJobsBridge;
  readonly health?: SovereignHealthBridge;
  readonly profile?: SovereignProfileBridge;
  readonly preferences?: SovereignPreferencesBridge;
  readonly projects?: SovereignProjectsBridge;
  readonly workspaces?: SovereignWorkspacesBridge;
  readonly registry?: {
    selectSource(kind: import('../../shared/registry-contracts.js').RegistryEntityKind): Promise<unknown>;
    list(kind: import('../../shared/registry-contracts.js').RegistryEntityKind, query: unknown): Promise<unknown>;
    create(kind: import('../../shared/registry-contracts.js').RegistryEntityKind, request: unknown): Promise<unknown>;
    get(kind: import('../../shared/registry-contracts.js').RegistryEntityKind, id: string): Promise<unknown>;
    update(kind: import('../../shared/registry-contracts.js').RegistryEntityKind, id: string, request: unknown): Promise<unknown>;
    changeStatus(kind: import('../../shared/registry-contracts.js').RegistryEntityKind, id: string, operation: string, expected_revision: number): Promise<unknown>;
    refresh(kind: import('../../shared/registry-contracts.js').RegistryEntityKind, id: string): Promise<unknown>;
  };
}

declare global {
  interface Window {
    readonly sovereign: SovereignBridge;
  }
}

export {};
