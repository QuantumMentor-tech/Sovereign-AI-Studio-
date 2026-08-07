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

declare global {
  interface Window {
    sovereign: {
      readonly desktop: {
        getAppRuntimeInfo(): Promise<AppRuntimeInfo>;
      };
      readonly backend: {
        getStatus(): Promise<BackendStatusSnapshot>;
        restart(): Promise<BackendRestartResult>;
        onStatusChanged(listener: (status: BackendStatusSnapshot) => void): () => void;
      };
      readonly tasks: {
        getCatalog(): Promise<TaskCatalogResponse>;
      };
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
    };
  }
}
