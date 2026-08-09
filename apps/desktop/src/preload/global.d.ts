/**
 * Global type declarations for the preload bridge — Step 23 (updated from Step 20).
 * Describes the shape of window.sovereign as exposed by contextBridge.
 * No token, host, port, PID, generic IPC, or internal details.
 * Step 23: added cancel and onEvent to jobs bridge.
 */
import type { AppRuntimeInfo } from '../shared/contracts/app-runtime-info.js';
import type {
  BackendStatusSnapshot,
  BackendRestartResult,
} from '../shared/backend-contracts.js';
import type {
  TaskCatalogResponse,
  JobSnapshot,
  JobSubmitRequest,
  JobListQuery,
  JobListResponse,
} from '../shared/task-contracts.js';
import type { JobEventEnvelope } from '../shared/job-event-contracts.js';
import type { HealthSnapshot } from '../shared/health-contracts.js';
import type { ProfileSnapshot, ProfileUpdateRequest } from '../shared/profile-contracts.js';
import type { PreferencesSnapshot, PreferencesPatchRequest } from '../shared/preferences-contracts.js';
import type { ProjectListResponse, ProjectSnapshot, ProjectCreateRequest, ProjectUpdateRequest } from '../shared/project-contracts.js';
import type { WorkspaceListResponse, WorkspaceSnapshot, WorkspaceCreateRequest, WorkspaceUpdateRequest, WorkspaceSelectionSnapshot, WorkspaceSelectionRequest } from '../shared/workspace-contracts.js';

declare global {
  interface Window {
    sovereign: {
      readonly desktop: { getAppRuntimeInfo(): Promise<AppRuntimeInfo>; };
      readonly backend: {
        getStatus(): Promise<BackendStatusSnapshot>;
        restart(): Promise<BackendRestartResult>;
        onStatusChanged(listener: (status: BackendStatusSnapshot) => void): () => void;
      };
      readonly tasks: { getCatalog(): Promise<TaskCatalogResponse>; };
      readonly jobs: {
        submit(request: JobSubmitRequest): Promise<JobSnapshot>;
        get(jobId: string): Promise<JobSnapshot | null>;
        list(query: JobListQuery): Promise<JobListResponse>;
        cancel(jobId: string): Promise<JobSnapshot>;
        onEvent(listener: (event: JobEventEnvelope) => void): () => void;
      };
      readonly health?: {
        get(): Promise<HealthSnapshot>;
        refresh(): Promise<HealthSnapshot>;
        onChanged(listener: (snap: HealthSnapshot) => void): () => void;
      };
      readonly profile?: {
        get(): Promise<ProfileSnapshot>;
        update(request: ProfileUpdateRequest): Promise<{ snapshot: ProfileSnapshot; conflict: boolean }>;
      };
      readonly preferences?: {
        get(): Promise<PreferencesSnapshot>;
        update(request: PreferencesPatchRequest): Promise<{ snapshot: PreferencesSnapshot; conflict: boolean }>;
      };
      readonly projects?: {
        list(opts?: { status?: string; q?: string; limit?: number }): Promise<ProjectListResponse>;
        create(req: ProjectCreateRequest): Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>;
        get(projectId: string): Promise<ProjectSnapshot | null>;
        update(projectId: string, req: ProjectUpdateRequest): Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>;
        archive(projectId: string, expected_revision: number): Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>;
        restore(projectId: string, expected_revision: number): Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>;
      };
      readonly workspaces?: {
        list(projectId: string, opts?: { status?: string; q?: string; limit?: number }): Promise<WorkspaceListResponse>;
        create(projectId: string, req: WorkspaceCreateRequest): Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>;
        get(workspaceId: string): Promise<WorkspaceSnapshot | null>;
        update(workspaceId: string, req: WorkspaceUpdateRequest): Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>;
        archive(workspaceId: string, expected_revision: number): Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>;
        restore(workspaceId: string, expected_revision: number): Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>;
        getSelection(): Promise<WorkspaceSelectionSnapshot>;
        setSelection(req: WorkspaceSelectionRequest): Promise<{ snapshot: WorkspaceSelectionSnapshot; conflict: boolean }>;
      };
      readonly registry?: {
        selectSource(kind: import('../shared/registry-contracts.js').RegistryEntityKind): Promise<import('../shared/registry-contracts.js').SourceSelectionOutcome>;
        list(kind: import('../shared/registry-contracts.js').RegistryEntityKind, query: import('../shared/registry-contracts.js').RegistryListQuery): Promise<unknown>;
        create(kind: import('../shared/registry-contracts.js').RegistryEntityKind, request: unknown): Promise<unknown>;
        get(kind: import('../shared/registry-contracts.js').RegistryEntityKind, id: string): Promise<unknown>;
        update(kind: import('../shared/registry-contracts.js').RegistryEntityKind, id: string, request: unknown): Promise<unknown>;
        changeStatus(kind: import('../shared/registry-contracts.js').RegistryEntityKind, id: string, operation: import('../shared/registry-contracts.js').RegistryStatusOperation, expected_revision: number): Promise<unknown>;
        refresh(kind: import('../shared/registry-contracts.js').RegistryEntityKind, id: string): Promise<unknown>;
      };
    };
  }
}
