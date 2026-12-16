/**
 * Preload script — runs in a privileged context before the renderer loads.
 * Exposes ONLY the approved typed bridge via contextBridge.
 * Step 23: added cancel and onEvent to jobs bridge.
 *
 * Rules:
 *  - Do NOT expose ipcRenderer directly.
 *  - Do NOT expose process, require, Buffer, or Electron objects.
 *  - Do NOT expose filesystem APIs.
 *  - Do NOT expose shell APIs.
 *  - Do NOT expose environment variables.
 *  - Do NOT expose backend token, host, port, or PID.
 *  - Do NOT expose generic IPC methods.
 *  - Bridge must be minimal, readonly, typed, and frozen.
 */

import { contextBridge, ipcRenderer } from 'electron';
import { IpcChannels } from '../shared/ipc/channels.js';
import { BackendIpcChannels } from '../shared/backend-ipc-channels.js';
import { TaskIpcChannels } from '../shared/task-ipc-channels.js';
import { HealthIpcChannels } from '../shared/health-ipc-channels.js';
import { ProfileIpcChannels } from '../shared/profile-ipc-channels.js';
import { ProjectWorkspaceIpcChannels } from '../shared/project-workspace-ipc-channels.js';
import { RegistryIpcChannels } from '../shared/registry-ipc-channels.js';
import { BackupRecoveryIpcChannels } from '../shared/backup-recovery-ipc-channels.js';
import { HardwareIpcChannels } from '../shared/hardware-ipc-channels.js';
import { ModelDiscoveryIpcChannels } from '../shared/model-discovery-ipc-channels.js';
import { RuntimeIpcChannels } from '../shared/runtime-ipc-channels.js';
import { ModelProfileIpcChannels } from '../shared/model-profile-ipc-channels.js';
import { SessionIpcChannels } from '../shared/session-ipc-channels.js';
import { GenerationIpcChannels } from '../shared/generation-ipc-channels.js';
import { BenchmarkIpcChannels } from '../shared/benchmark-ipc-channels.js';
import { ProviderIpcChannels } from '../shared/provider-ipc-channels.js';
import { CompatibleProviderIpcChannels } from '../shared/compatible-provider-ipc-channels.js';
import { PROVIDER_SECURITY_IPC_CHANNELS } from '../shared/provider-security-ipc-channels.js';
import { TASK_ROUTING_IPC_CHANNELS } from '../shared/task-routing-ipc-channels.js';
import { PLANNING_IPC_CHANNELS } from '../shared/planning-ipc-channels.js';
import { AGENT_REGISTRY_IPC_CHANNELS } from '../shared/agent-registry-ipc-channels.js';
import { MODEL_SELECTION_IPC_CHANNELS } from '../shared/model-selection-ipc-channels.js';
import { AUTHORIZATION_IPC_CHANNELS } from '../shared/authorization-ipc-channels.js';
import { EXECUTION_IPC_CHANNELS } from '../shared/execution-ipc-channels.js';
import { OBSERVABILITY_IPC_CHANNELS } from '../shared/observability-ipc-channels.js';
import { TOOL_IPC_CHANNELS } from '../shared/tool-ipc-channels.js';
import { WORKSPACE_TOOL_IPC_CHANNELS } from '../shared/workspace-tool-ipc-channels.js';
import { TERMINAL_IPC_CHANNELS } from '../shared/terminal-ipc-channels.js';
import { BROWSER_RESEARCH_IPC_CHANNELS } from '../shared/browser-research-ipc-channels.js';
import { PRODUCTIVITY_TOOL_IPC_CHANNELS } from '../shared/productivity-tool-ipc-channels.js';
import { EXTENSION_IPC_CHANNELS } from '../shared/extension-ipc-channels.js';
import { SESSION_MEMORY_IPC_CHANNELS } from '../shared/session-memory-ipc-channels.js';
import { LONG_TERM_MEMORY_IPC_CHANNELS } from '../shared/long-term-memory-ipc-channels.js';
import { PROJECT_MEMORY_IPC_CHANNELS } from '../shared/project-memory-ipc-channels.js';
import { KNOWLEDGE_IPC_CHANNELS } from '../shared/knowledge-ipc-channels.js';
import { RETRIEVAL_IPC_CHANNELS } from '../shared/retrieval-ipc-channels.js';
import { RAG_IPC_CHANNELS } from '../shared/rag-ipc-channels.js';
import { GENERAL_ASSISTANT_IPC_CHANNELS } from '../shared/general-assistant-ipc-channels.js';
import { CODING_AGENT_IPC_CHANNELS } from '../shared/coding-agent-ipc-channels.js';
import { WRITING_AGENT_IPC_CHANNELS } from '../shared/writing-agent-ipc-channels.js';
import { BUSINESS_AGENT_IPC_CHANNELS } from '../shared/business-agent-ipc-channels.js';
import { RESEARCH_AGENT_IPC_CHANNELS } from '../shared/research-agent-ipc-channels.js';
import { MARKETING_AGENT_IPC_CHANNELS } from '../shared/marketing-agent-ipc-channels.js';
import { EVALUATION_IPC_CHANNELS } from '../shared/evaluation-ipc-channels.js';
import { GIT_IPC_CHANNELS } from '../shared/git-ipc-channels.js';
import type {
  CompatibleProviderCreateRequest,
  CompatibleProviderRecord,
  CompatibleProviderUpdateRequest,
} from '../shared/compatible-provider-contracts.js';
import type {
  NormalizedProviderModel,
  ProviderBridgeResult,
  ProviderGenerateRequestInput,
  ProviderGenerateResponse,
  ProviderProbeResult,
  ProviderRecord,
  ProviderUsageRecord,
} from '../shared/provider-contracts.js';
import type {
  BenchmarkBridgeResult,
  BenchmarkComparisonResponse,
  BenchmarkListQuery,
  BenchmarkRunDetailResponse,
  BenchmarkRunRecord,
  BenchmarkStartResponse,
  BenchmarkSuiteDefinition,
  BenchmarkSuiteId,
  ProfileBenchmarkSummary,
  RefreshedResourceEstimateResponse,
  ResourceCalibrationRecord,
} from '../shared/benchmark-contracts.js';
import {
  validateGenerationEventEnvelope,
  type GenerationBridgeResult, type GenerationEventEnvelope,
  type GenerationSnapshot, type GenerationStartRequest,
} from '../shared/generation-contracts.js';
import type {
  PromptTemplate, PromptTemplateCreateRequest, PromptTemplateListFilter,
  PromptTemplateListResponse, PromptTemplateUpdateRequest,
} from '../shared/prompt-template-contracts.js';
import type {
  GenerationPreset, GenerationPresetCreateRequest, GenerationPresetListFilter,
  GenerationPresetListResponse, GenerationPresetUpdateRequest,
  PresetCompatibilityRequest, PresetCompatibilityResult,
} from '../shared/generation-preset-contracts.js';
import type {
  ContextPlanResult, ContextPreviewRequest, GenerationSession,
  GenerationSessionCreateRequest, GenerationSessionListFilter,
  GenerationSessionListResponse, GenerationSessionUpdateRequest,
  SessionBridgeResult, SessionGenerateQueuedResult, SessionGenerateRequest,
  SessionMessageListResponse,
} from '../shared/session-contracts.js';
import type {
  MemoryEstimate, ModelFamily, ModelFamilyCreateRequest, ModelFamilyUpdateRequest,
  ModelProfile, ModelProfileBridgeResult, ModelVariant, ModelVariantUpdateRequest,
  ProfileCompatibilityResult, ProfileCreateRequest, ProfileDefaultResult,
  ProfileRecommendation, ProfileStatusResult, ProfileTestQueuedResult,
  ProfileUpdateRequest as ModelProfileUpdateRequest, VariantAssignmentResult,
} from '../shared/model-profile-contracts.js';
import type { AppRuntimeInfo } from '../shared/contracts/app-runtime-info.js';
import type { BackendStatusSnapshot, BackendRestartResult } from '../shared/backend-contracts.js';
import type { TaskCatalogResponse, JobSnapshot, JobSubmitRequest, JobListQuery, JobListResponse } from '../shared/task-contracts.js';
import type { JobEventEnvelope } from '../shared/job-event-contracts.js';
import { isJobEventEnvelope } from '../shared/job-event-contracts.js';
import type { HealthSnapshot } from '../shared/health-contracts.js';
import { isHealthSnapshot } from '../shared/health-contracts.js';
import type { ProfileSnapshot, ProfileUpdateRequest } from '../shared/profile-contracts.js';
import { isProfileSnapshot } from '../shared/profile-contracts.js';
import type { PreferencesSnapshot, PreferencesPatchRequest } from '../shared/preferences-contracts.js';
import { isPreferencesSnapshot } from '../shared/preferences-contracts.js';
import type { ProjectListResponse, ProjectSnapshot, ProjectCreateRequest, ProjectUpdateRequest } from '../shared/project-contracts.js';
import type { WorkspaceListResponse, WorkspaceSnapshot, WorkspaceCreateRequest, WorkspaceUpdateRequest, WorkspaceSelectionSnapshot, WorkspaceSelectionRequest } from '../shared/workspace-contracts.js';
import type {
  RegistryEntityKind, RegistryListQuery, RegistryStatusOperation,
  SourceSelectionOutcome,
} from '../shared/registry-contracts.js';

/** The public bridge shape exposed on window.sovereign.desktop */
const desktopBridge = Object.freeze({
  /**
   * Request runtime information from the main process.
   * Returns a readonly AppRuntimeInfo object.
   */
  getAppRuntimeInfo: (): Promise<AppRuntimeInfo> =>
    ipcRenderer.invoke(IpcChannels.GET_APP_RUNTIME_INFO) as Promise<AppRuntimeInfo>,
});

/** The public backend bridge — sanitized status and lifecycle control only. */
const backendBridge = Object.freeze({
  /** Get the current sanitized backend status snapshot. */
  getStatus: (): Promise<BackendStatusSnapshot> =>
    ipcRenderer.invoke(BackendIpcChannels.GET_STATUS) as Promise<BackendStatusSnapshot>,

  /** Request a controlled backend restart. */
  restart: (): Promise<BackendRestartResult> =>
    ipcRenderer.invoke(BackendIpcChannels.RESTART) as Promise<BackendRestartResult>,

  /**
   * Subscribe to backend status-changed events from main.
   * Returns an unsubscribe function — must be called during component cleanup.
   * The Electron event object is never forwarded to the renderer.
   */
  onStatusChanged: (listener: (status: BackendStatusSnapshot) => void): (() => void) => {
    const wrappedListener = (_event: Electron.IpcRendererEvent, rawSnapshot: unknown) => {
      if (
        typeof rawSnapshot === 'object' &&
        rawSnapshot !== null &&
        typeof (rawSnapshot as Record<string, unknown>)['status'] === 'string' &&
        typeof (rawSnapshot as Record<string, unknown>)['revision'] === 'number' &&
        Number.isInteger((rawSnapshot as Record<string, unknown>)['revision']) &&
        ((rawSnapshot as Record<string, unknown>)['revision'] as number) >= 0
      ) {
        listener(rawSnapshot as BackendStatusSnapshot);
      }
    };

    ipcRenderer.on(BackendIpcChannels.STATUS_CHANGED, wrappedListener);

    // Return unsubscribe function that removes the exact registered listener
    return () => {
      ipcRenderer.removeListener(BackendIpcChannels.STATUS_CHANGED, wrappedListener);
    };
  },
});

contextBridge.exposeInMainWorld('sovereign', {
  desktop: desktopBridge,
  backend: backendBridge,
  tasks: Object.freeze({
    getCatalog: (): Promise<TaskCatalogResponse> =>
      ipcRenderer.invoke(TaskIpcChannels.GET_CATALOG) as Promise<TaskCatalogResponse>,
  }),
  jobs: Object.freeze({
    submit: (request: JobSubmitRequest): Promise<JobSnapshot> =>
      ipcRenderer.invoke(TaskIpcChannels.SUBMIT_JOB, request) as Promise<JobSnapshot>,
    get: (jobId: string): Promise<JobSnapshot | null> =>
      ipcRenderer.invoke(TaskIpcChannels.GET_JOB, jobId) as Promise<JobSnapshot | null>,
    list: (query: JobListQuery): Promise<JobListResponse> =>
      ipcRenderer.invoke(TaskIpcChannels.LIST_JOBS, query) as Promise<JobListResponse>,
    cancel: (jobId: string): Promise<JobSnapshot> =>
      ipcRenderer.invoke(TaskIpcChannels.CANCEL_JOB, jobId) as Promise<JobSnapshot>,
    onEvent: (listener: (event: JobEventEnvelope) => void): (() => void) => {
      const wrappedListener = (_ev: Electron.IpcRendererEvent, rawEvent: unknown) => {
        if (isJobEventEnvelope(rawEvent)) {
          listener(rawEvent);
        }
      };
      ipcRenderer.on(TaskIpcChannels.JOB_EVENT, wrappedListener);
      return () => {
        ipcRenderer.removeListener(TaskIpcChannels.JOB_EVENT, wrappedListener);
      };
    },
  }),
  health: Object.freeze({
    get: (): Promise<HealthSnapshot> =>
      ipcRenderer.invoke(HealthIpcChannels.GET) as Promise<HealthSnapshot>,
    refresh: (): Promise<HealthSnapshot> =>
      ipcRenderer.invoke(HealthIpcChannels.REFRESH) as Promise<HealthSnapshot>,
    onChanged: (listener: (snap: HealthSnapshot) => void): (() => void) => {
      const wrappedListener = (_ev: Electron.IpcRendererEvent, rawSnap: unknown) => {
        if (isHealthSnapshot(rawSnap)) {
          listener(rawSnap);
        }
      };
      ipcRenderer.on(HealthIpcChannels.CHANGED, wrappedListener);
      return () => {
        ipcRenderer.removeListener(HealthIpcChannels.CHANGED, wrappedListener);
      };
    },
  }),
  profile: Object.freeze({
    get: (): Promise<ProfileSnapshot> =>
      ipcRenderer.invoke(ProfileIpcChannels.PROFILE_GET) as Promise<ProfileSnapshot>,
    update: (request: ProfileUpdateRequest): Promise<{ snapshot: ProfileSnapshot; conflict: boolean }> =>
      ipcRenderer.invoke(ProfileIpcChannels.PROFILE_UPDATE, request) as Promise<{ snapshot: ProfileSnapshot; conflict: boolean }>,
  }),
  preferences: Object.freeze({
    get: (): Promise<PreferencesSnapshot> =>
      ipcRenderer.invoke(ProfileIpcChannels.PREFERENCES_GET) as Promise<PreferencesSnapshot>,
    update: (request: PreferencesPatchRequest): Promise<{ snapshot: PreferencesSnapshot; conflict: boolean }> =>
      ipcRenderer.invoke(ProfileIpcChannels.PREFERENCES_UPDATE, request) as Promise<{ snapshot: PreferencesSnapshot; conflict: boolean }>,
  }),
  projects: Object.freeze({
    list: (opts?: { status?: string; q?: string; limit?: number }) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.PROJECTS_LIST, opts) as Promise<ProjectListResponse>,
    create: (req: ProjectCreateRequest) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.PROJECTS_CREATE, req) as Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>,
    get: (projectId: string) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.PROJECTS_GET, projectId) as Promise<ProjectSnapshot | null>,
    update: (projectId: string, req: ProjectUpdateRequest) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.PROJECTS_UPDATE, projectId, req) as Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>,
    archive: (projectId: string, expected_revision: number) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.PROJECTS_ARCHIVE, projectId, { expected_revision }) as Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>,
    restore: (projectId: string, expected_revision: number) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.PROJECTS_RESTORE, projectId, { expected_revision }) as Promise<{ snapshot: ProjectSnapshot; conflict: boolean }>,
  }),
  workspaces: Object.freeze({
    list: (projectId: string, opts?: { status?: string; q?: string; limit?: number }) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.WORKSPACES_LIST, { projectId, ...opts }) as Promise<WorkspaceListResponse>,
    create: (projectId: string, req: WorkspaceCreateRequest) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.WORKSPACES_CREATE, projectId, req) as Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>,
    get: (workspaceId: string) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.WORKSPACES_GET, workspaceId) as Promise<WorkspaceSnapshot | null>,
    update: (workspaceId: string, req: WorkspaceUpdateRequest) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.WORKSPACES_UPDATE, workspaceId, req) as Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>,
    archive: (workspaceId: string, expected_revision: number) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.WORKSPACES_ARCHIVE, workspaceId, { expected_revision }) as Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>,
    restore: (workspaceId: string, expected_revision: number) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.WORKSPACES_RESTORE, workspaceId, { expected_revision }) as Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }>,
    getSelection: () =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.WORKSPACES_GET_SELECTION) as Promise<WorkspaceSelectionSnapshot>,
    setSelection: (req: WorkspaceSelectionRequest) =>
      ipcRenderer.invoke(ProjectWorkspaceIpcChannels.WORKSPACES_SET_SELECTION, req) as Promise<{ snapshot: WorkspaceSelectionSnapshot; conflict: boolean }>,
  }),
  registry: Object.freeze({
    selectSource: (kind: RegistryEntityKind): Promise<SourceSelectionOutcome> =>
      ipcRenderer.invoke(RegistryIpcChannels.SELECT_SOURCE, kind) as Promise<SourceSelectionOutcome>,
    list: (kind: RegistryEntityKind, query: RegistryListQuery): Promise<unknown> =>
      ipcRenderer.invoke(RegistryIpcChannels.LIST, kind, query),
    create: (kind: RegistryEntityKind, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RegistryIpcChannels.CREATE, kind, request),
    get: (kind: RegistryEntityKind, id: string): Promise<unknown> =>
      ipcRenderer.invoke(RegistryIpcChannels.GET, kind, id),
    update: (kind: RegistryEntityKind, id: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RegistryIpcChannels.UPDATE, kind, id, request),
    changeStatus: (kind: RegistryEntityKind, id: string, operation: RegistryStatusOperation, expected_revision: number): Promise<unknown> =>
      ipcRenderer.invoke(RegistryIpcChannels.CHANGE_STATUS, kind, id, operation, expected_revision),
    refresh: (kind: RegistryEntityKind, id: string): Promise<unknown> =>
      ipcRenderer.invoke(RegistryIpcChannels.REFRESH, kind, id),
  }),
  backup: Object.freeze({
    selectOutput: (): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.BACKUP_SELECT_OUTPUT),
    create: (token: string, overwriteConfirmed: boolean): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.BACKUP_CREATE, token, overwriteConfirmed),
    selectInput: (): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.BACKUP_SELECT_INPUT),
    validate: (token: string): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.BACKUP_VALIDATE, token),
  }),
  export: Object.freeze({
    selectOutput: (): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.EXPORT_SELECT_OUTPUT),
    create: (token: string): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.EXPORT_CREATE, token),
  }),
  import: Object.freeze({
    selectInput: (): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.IMPORT_SELECT_INPUT),
    plan: (token: string): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.IMPORT_PLAN, token),
    apply: (token: string, conflictResolutions: unknown[]): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.IMPORT_APPLY, token, conflictResolutions),
  }),
  recovery: Object.freeze({
    selectBackup: (): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.RECOVERY_SELECT_BACKUP),
    validate: (token: string): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.RECOVERY_VALIDATE, token),
    restore: (token: string, confirmed: boolean): Promise<unknown> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.RECOVERY_RESTORE, token, confirmed),
    getHistory: (): Promise<unknown[]> =>
      ipcRenderer.invoke(BackupRecoveryIpcChannels.RECOVERY_GET_HISTORY) as Promise<unknown[]>,
  }),
  hardware: Object.freeze({
    get: (): Promise<unknown> =>
      ipcRenderer.invoke(HardwareIpcChannels.GET),
    refresh: (): Promise<unknown> =>
      ipcRenderer.invoke(HardwareIpcChannels.REFRESH),
  }),
  models: Object.freeze({
    discovery: Object.freeze({
      selectSource: (sourceKind: string): Promise<unknown> =>
        ipcRenderer.invoke(ModelDiscoveryIpcChannels.SELECT_SOURCE, sourceKind),
      start: (token: string, projectId: string, workspaceId: string | null): Promise<unknown> =>
        ipcRenderer.invoke(ModelDiscoveryIpcChannels.START, token, projectId, workspaceId),
      listRuns: (projectId: string): Promise<unknown[]> =>
        ipcRenderer.invoke(ModelDiscoveryIpcChannels.LIST_RUNS, projectId) as Promise<unknown[]>,
      getRun: (runId: string): Promise<unknown> =>
        ipcRenderer.invoke(ModelDiscoveryIpcChannels.GET_RUN, runId),
      listCandidates: (runId: string): Promise<unknown[]> =>
        ipcRenderer.invoke(ModelDiscoveryIpcChannels.LIST_CANDIDATES, runId) as Promise<unknown[]>,
      registerCandidate: (
        candidateId: string, projectId: string,
        workspaceId: string | null, displayName: string | null
      ): Promise<unknown> =>
        ipcRenderer.invoke(ModelDiscoveryIpcChannels.REGISTER_CANDIDATE,
          candidateId, projectId, workspaceId, displayName),
      ignoreCandidate: (candidateId: string): Promise<unknown> =>
        ipcRenderer.invoke(ModelDiscoveryIpcChannels.IGNORE_CANDIDATE, candidateId),
      refreshSource: (modelId: string): Promise<unknown> =>
        ipcRenderer.invoke(ModelDiscoveryIpcChannels.REFRESH_SOURCE, modelId),
      getMetadata: (modelId: string): Promise<unknown> =>
        ipcRenderer.invoke(ModelDiscoveryIpcChannels.GET_METADATA, modelId),
    }),
  }),
  runtime: Object.freeze({
    listAdapters: (): Promise<unknown> =>
      ipcRenderer.invoke(RuntimeIpcChannels.LIST_ADAPTERS),
    probeAdapters: (): Promise<unknown> =>
      ipcRenderer.invoke(RuntimeIpcChannels.PROBE_ADAPTERS),
    getCompatibility: (modelId: string, adapterId?: string): Promise<unknown> =>
      ipcRenderer.invoke(RuntimeIpcChannels.GET_COMPATIBILITY, modelId, adapterId),
    prepareModel: (modelId: string, adapterId: string): Promise<unknown> =>
      ipcRenderer.invoke(RuntimeIpcChannels.PREPARE_MODEL, modelId, adapterId),
    generateOnce: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RuntimeIpcChannels.GENERATE_ONCE, request),
    stop: (): Promise<unknown> =>
      ipcRenderer.invoke(RuntimeIpcChannels.STOP),
    getStatus: (): Promise<unknown> =>
      ipcRenderer.invoke(RuntimeIpcChannels.GET_STATUS),
  }),
  modelProfiles: Object.freeze({
    list: (modelId: string, includeArchived = false): Promise<ModelProfileBridgeResult<ModelProfile[]>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.LIST, modelId, includeArchived),
    create: (modelId: string, request: ProfileCreateRequest): Promise<ModelProfileBridgeResult<ModelProfile>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.CREATE, modelId, request),
    get: (profileId: string): Promise<ModelProfileBridgeResult<ModelProfile>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.GET, profileId),
    update: (profileId: string, request: ModelProfileUpdateRequest): Promise<ModelProfileBridgeResult<ModelProfile>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.UPDATE, profileId, request),
    duplicate: (profileId: string, newName: string): Promise<ModelProfileBridgeResult<ModelProfile>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.DUPLICATE, profileId, newName),
    archive: (profileId: string): Promise<ModelProfileBridgeResult<ProfileStatusResult>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.ARCHIVE, profileId),
    restore: (profileId: string): Promise<ModelProfileBridgeResult<ProfileStatusResult>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.RESTORE, profileId),
    setDefault: (profileId: string, expectedRevision: number): Promise<ModelProfileBridgeResult<ProfileDefaultResult>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.SET_DEFAULT, profileId, expectedRevision),
    getCompatibility: (profileId: string): Promise<ModelProfileBridgeResult<ProfileCompatibilityResult>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.GET_COMPATIBILITY, profileId),
    recommend: (modelId: string): Promise<ModelProfileBridgeResult<ProfileRecommendation>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.RECOMMEND, modelId),
    test: (profileId: string): Promise<ModelProfileBridgeResult<ProfileTestQueuedResult>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.TEST, profileId),
    getVariant: (modelId: string): Promise<ModelProfileBridgeResult<ModelVariant>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.GET_VARIANT, modelId),
    updateVariant: (modelId: string, request: ModelVariantUpdateRequest): Promise<ModelProfileBridgeResult<ModelVariant>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.UPDATE_VARIANT, modelId, request),
    listFamilies: (projectId: string): Promise<ModelProfileBridgeResult<ModelFamily[]>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.LIST_FAMILIES, projectId),
    createFamily: (request: ModelFamilyCreateRequest): Promise<ModelProfileBridgeResult<ModelFamily>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.CREATE_FAMILY, request),
    getFamily: (familyId: string): Promise<ModelProfileBridgeResult<ModelFamily>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.GET_FAMILY, familyId),
    updateFamily: (familyId: string, request: ModelFamilyUpdateRequest): Promise<ModelProfileBridgeResult<ModelFamily>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.UPDATE_FAMILY, familyId, request),
    assignVariant: (familyId: string, modelId: string): Promise<ModelProfileBridgeResult<VariantAssignmentResult>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.ASSIGN_VARIANT, familyId, modelId),
    getMemoryEstimate: (modelId: string, contextSize: number): Promise<ModelProfileBridgeResult<MemoryEstimate>> =>
      ipcRenderer.invoke(ModelProfileIpcChannels.GET_MEMORY_ESTIMATE, modelId, contextSize),
  }),
  promptTemplates: Object.freeze({
    list: (filter?: PromptTemplateListFilter): Promise<SessionBridgeResult<PromptTemplateListResponse>> =>
      ipcRenderer.invoke(SessionIpcChannels.PROMPT_TEMPLATE_LIST, filter),
    create: (request: PromptTemplateCreateRequest): Promise<SessionBridgeResult<PromptTemplate>> =>
      ipcRenderer.invoke(SessionIpcChannels.PROMPT_TEMPLATE_CREATE, request),
    get: (templateId: string): Promise<SessionBridgeResult<PromptTemplate>> =>
      ipcRenderer.invoke(SessionIpcChannels.PROMPT_TEMPLATE_GET, templateId),
    update: (templateId: string, request: PromptTemplateUpdateRequest): Promise<SessionBridgeResult<PromptTemplate>> =>
      ipcRenderer.invoke(SessionIpcChannels.PROMPT_TEMPLATE_UPDATE, templateId, request),
    archive: (templateId: string, expectedRevision: number): Promise<SessionBridgeResult<PromptTemplate>> =>
      ipcRenderer.invoke(SessionIpcChannels.PROMPT_TEMPLATE_ARCHIVE, templateId, expectedRevision),
    restore: (templateId: string, expectedRevision: number): Promise<SessionBridgeResult<PromptTemplate>> =>
      ipcRenderer.invoke(SessionIpcChannels.PROMPT_TEMPLATE_RESTORE, templateId, expectedRevision),
  }),
  generationPresets: Object.freeze({
    list: (filter?: GenerationPresetListFilter): Promise<SessionBridgeResult<GenerationPresetListResponse>> =>
      ipcRenderer.invoke(SessionIpcChannels.PRESET_LIST, filter),
    create: (request: GenerationPresetCreateRequest): Promise<SessionBridgeResult<GenerationPreset>> =>
      ipcRenderer.invoke(SessionIpcChannels.PRESET_CREATE, request),
    get: (presetId: string): Promise<SessionBridgeResult<GenerationPreset>> =>
      ipcRenderer.invoke(SessionIpcChannels.PRESET_GET, presetId),
    update: (presetId: string, request: GenerationPresetUpdateRequest): Promise<SessionBridgeResult<GenerationPreset>> =>
      ipcRenderer.invoke(SessionIpcChannels.PRESET_UPDATE, presetId, request),
    archive: (presetId: string, expectedRevision: number): Promise<SessionBridgeResult<GenerationPreset>> =>
      ipcRenderer.invoke(SessionIpcChannels.PRESET_ARCHIVE, presetId, expectedRevision),
    restore: (presetId: string, expectedRevision: number): Promise<SessionBridgeResult<GenerationPreset>> =>
      ipcRenderer.invoke(SessionIpcChannels.PRESET_RESTORE, presetId, expectedRevision),
    checkCompatibility: (presetId: string, request: PresetCompatibilityRequest): Promise<SessionBridgeResult<PresetCompatibilityResult>> =>
      ipcRenderer.invoke(SessionIpcChannels.PRESET_COMPATIBILITY, presetId, request),
  }),
  sessions: Object.freeze({
    list: (filter?: GenerationSessionListFilter): Promise<SessionBridgeResult<GenerationSessionListResponse>> =>
      ipcRenderer.invoke(SessionIpcChannels.SESSION_LIST, filter),
    create: (request: GenerationSessionCreateRequest): Promise<SessionBridgeResult<GenerationSession>> =>
      ipcRenderer.invoke(SessionIpcChannels.SESSION_CREATE, request),
    get: (sessionId: string): Promise<SessionBridgeResult<GenerationSession>> =>
      ipcRenderer.invoke(SessionIpcChannels.SESSION_GET, sessionId),
    update: (sessionId: string, request: GenerationSessionUpdateRequest): Promise<SessionBridgeResult<GenerationSession>> =>
      ipcRenderer.invoke(SessionIpcChannels.SESSION_UPDATE, sessionId, request),
    archive: (sessionId: string, expectedRevision: number): Promise<SessionBridgeResult<GenerationSession>> =>
      ipcRenderer.invoke(SessionIpcChannels.SESSION_ARCHIVE, sessionId, expectedRevision),
    restore: (sessionId: string, expectedRevision: number): Promise<SessionBridgeResult<GenerationSession>> =>
      ipcRenderer.invoke(SessionIpcChannels.SESSION_RESTORE, sessionId, expectedRevision),
    listMessages: (sessionId: string): Promise<SessionBridgeResult<SessionMessageListResponse>> =>
      ipcRenderer.invoke(SessionIpcChannels.SESSION_LIST_MESSAGES, sessionId),
    previewContext: (sessionId: string, request?: ContextPreviewRequest): Promise<SessionBridgeResult<ContextPlanResult>> =>
      ipcRenderer.invoke(SessionIpcChannels.SESSION_CONTEXT_PREVIEW, sessionId, request),
    generate: (sessionId: string, request: SessionGenerateRequest): Promise<SessionBridgeResult<SessionGenerateQueuedResult>> =>
      ipcRenderer.invoke(SessionIpcChannels.SESSION_GENERATE, sessionId, request),
  }),
  generation: Object.freeze({
    start: (sessionId: string, request: GenerationStartRequest): Promise<GenerationBridgeResult<GenerationSnapshot>> =>
      ipcRenderer.invoke(GenerationIpcChannels.START_STREAM, sessionId, request),
    get: (generationRunId: string): Promise<GenerationBridgeResult<GenerationSnapshot>> =>
      ipcRenderer.invoke(GenerationIpcChannels.GET, generationRunId),
    cancel: (generationRunId: string): Promise<GenerationBridgeResult<GenerationSnapshot>> =>
      ipcRenderer.invoke(GenerationIpcChannels.CANCEL, generationRunId),
    onEvent: (listener: (event: GenerationEventEnvelope) => void): (() => void) => {
      const handler = (_event: Electron.IpcRendererEvent, raw: unknown) => {
        const validated = validateGenerationEventEnvelope(raw);
        if (validated) listener(validated);
      };
      ipcRenderer.on(GenerationIpcChannels.EVENT, handler);
      return () => {
        ipcRenderer.removeListener(GenerationIpcChannels.EVENT, handler);
      };
    },
  }),
  benchmarks: Object.freeze({
    listSuites: (): Promise<BenchmarkBridgeResult<{ suites: BenchmarkSuiteDefinition[] }>> =>
      ipcRenderer.invoke(BenchmarkIpcChannels.LIST_SUITES),
    start: (profileId: string, suite: BenchmarkSuiteId): Promise<BenchmarkBridgeResult<BenchmarkStartResponse>> =>
      ipcRenderer.invoke(BenchmarkIpcChannels.START, profileId, suite),
    list: (query?: BenchmarkListQuery): Promise<BenchmarkBridgeResult<{ runs: BenchmarkRunRecord[]; count: number }>> =>
      ipcRenderer.invoke(BenchmarkIpcChannels.LIST, query),
    get: (runId: string): Promise<BenchmarkBridgeResult<BenchmarkRunDetailResponse>> =>
      ipcRenderer.invoke(BenchmarkIpcChannels.GET, runId),
    cancel: (runId: string): Promise<BenchmarkBridgeResult<{ benchmark_run: BenchmarkRunRecord }>> =>
      ipcRenderer.invoke(BenchmarkIpcChannels.CANCEL, runId),
    getProfileSummary: (profileId: string): Promise<BenchmarkBridgeResult<ProfileBenchmarkSummary>> =>
      ipcRenderer.invoke(BenchmarkIpcChannels.GET_PROFILE_SUMMARY, profileId),
    getCalibrations: (profileId: string): Promise<BenchmarkBridgeResult<{ model_profile_id: string; calibrations: ResourceCalibrationRecord[] }>> =>
      ipcRenderer.invoke(BenchmarkIpcChannels.GET_CALIBRATIONS, profileId),
    refreshEstimate: (profileId: string): Promise<BenchmarkBridgeResult<RefreshedResourceEstimateResponse>> =>
      ipcRenderer.invoke(BenchmarkIpcChannels.REFRESH_ESTIMATE, profileId),
    compare: (runIds: string[], allowVariantComparison?: boolean): Promise<BenchmarkBridgeResult<BenchmarkComparisonResponse>> =>
      ipcRenderer.invoke(BenchmarkIpcChannels.COMPARE, runIds, allowVariantComparison),
  }),
  providers: Object.freeze({
    list: (): Promise<ProviderBridgeResult<{ providers: ProviderRecord[] }>> =>
      ipcRenderer.invoke(ProviderIpcChannels.LIST),
    setEnabled: (providerId: string, enabled: boolean): Promise<ProviderBridgeResult<{ provider: ProviderRecord }>> =>
      ipcRenderer.invoke(ProviderIpcChannels.SET_ENABLED, providerId, enabled),
    setCredential: (providerId: string, credential: string | null): Promise<ProviderBridgeResult<{ provider: ProviderRecord }>> =>
      ipcRenderer.invoke(ProviderIpcChannels.SET_CREDENTIAL, providerId, credential),
    probe: (providerId: string): Promise<ProviderBridgeResult<{ probe: ProviderProbeResult }>> =>
      ipcRenderer.invoke(ProviderIpcChannels.PROBE, providerId),
    listModels: (providerId: string): Promise<ProviderBridgeResult<{ models: NormalizedProviderModel[] }>> =>
      ipcRenderer.invoke(ProviderIpcChannels.LIST_MODELS, providerId),
    refreshModels: (providerId: string): Promise<ProviderBridgeResult<{ models: NormalizedProviderModel[] }>> =>
      ipcRenderer.invoke(ProviderIpcChannels.REFRESH_MODELS, providerId),
    generate: (providerId: string, payload: ProviderGenerateRequestInput): Promise<ProviderBridgeResult<{ response: ProviderGenerateResponse }>> =>
      ipcRenderer.invoke(ProviderIpcChannels.GENERATE, providerId, payload),
    cancel: (providerId: string, requestId: string): Promise<ProviderBridgeResult<{ cancelled: boolean }>> =>
      ipcRenderer.invoke(ProviderIpcChannels.CANCEL, providerId, requestId),
    listUsage: (providerId?: string, limit?: number): Promise<ProviderBridgeResult<{ usage: ProviderUsageRecord[] }>> =>
      ipcRenderer.invoke(ProviderIpcChannels.LIST_USAGE, providerId, limit),
  }),
  compatibleProviders: Object.freeze({
    list: (includeArchived?: boolean): Promise<ProviderBridgeResult<{ compatible_providers: CompatibleProviderRecord[] }>> =>
      ipcRenderer.invoke(CompatibleProviderIpcChannels.LIST, includeArchived),
    create: (body: CompatibleProviderCreateRequest): Promise<ProviderBridgeResult<{ compatible_provider: CompatibleProviderRecord }>> =>
      ipcRenderer.invoke(CompatibleProviderIpcChannels.CREATE, body),
    get: (id: string): Promise<ProviderBridgeResult<{ compatible_provider: CompatibleProviderRecord }>> =>
      ipcRenderer.invoke(CompatibleProviderIpcChannels.GET, id),
    update: (id: string, body: CompatibleProviderUpdateRequest): Promise<ProviderBridgeResult<{ compatible_provider: CompatibleProviderRecord }>> =>
      ipcRenderer.invoke(CompatibleProviderIpcChannels.UPDATE, id, body),
    archive: (id: string): Promise<ProviderBridgeResult<{ compatible_provider: CompatibleProviderRecord }>> =>
      ipcRenderer.invoke(CompatibleProviderIpcChannels.ARCHIVE, id),
    restore: (id: string): Promise<ProviderBridgeResult<{ compatible_provider: CompatibleProviderRecord }>> =>
      ipcRenderer.invoke(CompatibleProviderIpcChannels.RESTORE, id),
    setCredential: (id: string, credential: string | null): Promise<ProviderBridgeResult<{ compatible_provider: CompatibleProviderRecord }>> =>
      ipcRenderer.invoke(CompatibleProviderIpcChannels.SET_CREDENTIAL, id, credential),
    test: (id: string): Promise<ProviderBridgeResult<{ compatible_provider: CompatibleProviderRecord }>> =>
      ipcRenderer.invoke(CompatibleProviderIpcChannels.TEST, id),
    refreshModels: (id: string): Promise<ProviderBridgeResult<{ models: NormalizedProviderModel[] }>> =>
      ipcRenderer.invoke(CompatibleProviderIpcChannels.REFRESH_MODELS, id),
    setAllowlist: (id: string, enabledModelIds: string[]): Promise<ProviderBridgeResult<{ compatible_provider: CompatibleProviderRecord }>> =>
      ipcRenderer.invoke(CompatibleProviderIpcChannels.SET_ALLOWLIST, id, enabledModelIds),
  }),
  providerSecurity: Object.freeze({
    getStorageStatus: (): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.GET_STORAGE_STATUS),
    listCredentialMetadata: (): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.LIST_CREDENTIAL_METADATA),
    saveCredential: (input: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.SAVE_CREDENTIAL, input),
    revokeCredential: (providerId: string): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.REVOKE_CREDENTIAL, providerId),
    deleteCredential: (providerId: string): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.DELETE_CREDENTIAL, providerId),
    rehydrateVault: (): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.REHYDRATE_VAULT),
    getGatewayState: (): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.GET_GATEWAY_STATE),
    updateGatewayState: (body: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.UPDATE_GATEWAY_STATE, body),
    emergencyStop: (): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.EMERGENCY_STOP),
    listConsents: (providerId?: string): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.LIST_CONSENTS, providerId),
    grantConsent: (body: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.GRANT_CONSENT, body),
    revokeConsent: (consentId: string): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.REVOKE_CONSENT, consentId),
    previewOutbound: (body: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.PREVIEW_OUTBOUND, body),
    listUsageEvents: (providerId?: string, limit?: number): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.LIST_USAGE_EVENTS, providerId, limit),
    getUsageSummary: (): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.GET_USAGE_SUMMARY),
    listPricingProfiles: (): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.LIST_PRICING_PROFILES),
    upsertPricingProfile: (body: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.UPSERT_PRICING_PROFILE, body),
    listBudgetPolicies: (): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.LIST_BUDGET_POLICIES),
    upsertBudgetPolicy: (body: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.UPSERT_BUDGET_POLICY, body),
    listAuditEvents: (limit?: number): Promise<unknown> =>
      ipcRenderer.invoke(PROVIDER_SECURITY_IPC_CHANNELS.LIST_AUDIT_EVENTS, limit),
  }),
  routing: Object.freeze({
    createTaskRequest: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(TASK_ROUTING_IPC_CHANNELS.CREATE_TASK_REQUEST, request),
    listTaskRequests: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(TASK_ROUTING_IPC_CHANNELS.LIST_TASK_REQUESTS, query),
    getTaskRequest: (id: string): Promise<unknown> =>
      ipcRenderer.invoke(TASK_ROUTING_IPC_CHANNELS.GET_TASK_REQUEST, id),
    classify: (id: string): Promise<unknown> =>
      ipcRenderer.invoke(TASK_ROUTING_IPC_CHANNELS.CLASSIFY_TASK, id),
    route: (id: string): Promise<unknown> =>
      ipcRenderer.invoke(TASK_ROUTING_IPC_CHANNELS.ROUTE_TASK, id),
    getDecision: (id: string): Promise<unknown> =>
      ipcRenderer.invoke(TASK_ROUTING_IPC_CHANNELS.GET_DECISION, id),
    approve: (id: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(TASK_ROUTING_IPC_CHANNELS.APPROVE_DECISION, id, expectedRevision),
    reject: (id: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(TASK_ROUTING_IPC_CHANNELS.REJECT_DECISION, id, expectedRevision),
    refresh: (id: string): Promise<unknown> =>
      ipcRenderer.invoke(TASK_ROUTING_IPC_CHANNELS.REFRESH_DECISION, id),
  }),
  planning: Object.freeze({
    createPlan: (taskRequestId: string, strategy?: string): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.CREATE_PLAN, taskRequestId, strategy),
    listPlans: (taskRequestId: string): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.LIST_PLANS, taskRequestId),
    getPlan: (planId: string): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.GET_PLAN, planId),
    validatePlan: (planId: string): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.VALIDATE_PLAN, planId),
    simulatePlan: (planId: string): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.SIMULATE_PLAN, planId),
    approvePlan: (planId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.APPROVE_PLAN, planId, expectedRevision),
    rejectPlan: (planId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.REJECT_PLAN, planId, expectedRevision),
    revisePlan: (planId: string): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.REVISE_PLAN, planId),
    addStep: (planId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.ADD_STEP, planId, request),
    updateStep: (planId: string, stepId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.UPDATE_STEP, planId, stepId, request),
    removeStep: (planId: string, stepId: string): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.REMOVE_STEP, planId, stepId),
    addDependency: (planId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.ADD_DEPENDENCY, planId, request),
    removeDependency: (planId: string, dependencyId: string): Promise<unknown> =>
      ipcRenderer.invoke(PLANNING_IPC_CHANNELS.REMOVE_DEPENDENCY, planId, dependencyId),
  }),
  agents: Object.freeze({
    list: (): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.LIST_AGENTS),
    get: (agentId: string): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.GET_AGENT, agentId),
    listVersions: (agentId: string): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.LIST_AGENT_VERSIONS, agentId),
    getCompatibility: (agentId: string): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.GET_AGENT_COMPATIBILITY, agentId),
    enable: (agentId: string, confirmHighRisk?: boolean): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.ENABLE_AGENT, agentId, confirmHighRisk),
    disable: (agentId: string): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.DISABLE_AGENT, agentId),
    listSkills: (agentId: string): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.LIST_AGENT_SKILLS, agentId),
    assignSkill: (agentId: string, skillId: string, assignmentType?: string): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.ASSIGN_SKILL, agentId, skillId, assignmentType),
    unassignSkill: (agentId: string, skillId: string): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.UNASSIGN_SKILL, agentId, skillId),
  }),
  skills: Object.freeze({
    list: (): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.LIST_SKILLS),
    get: (skillId: string): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.GET_SKILL, skillId),
    listVersions: (skillId: string): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.LIST_SKILL_VERSIONS, skillId),
    getCompatibility: (skillId: string): Promise<unknown> =>
      ipcRenderer.invoke(AGENT_REGISTRY_IPC_CHANNELS.GET_SKILL_COMPATIBILITY, skillId),
  }),
  selection: Object.freeze({
    create: (planStepId: string, body: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MODEL_SELECTION_IPC_CHANNELS.CREATE, planStepId, body),
    getRequest: (selectionRequestId: string): Promise<unknown> =>
      ipcRenderer.invoke(MODEL_SELECTION_IPC_CHANNELS.GET_REQUEST, selectionRequestId),
    evaluate: (selectionRequestId: string): Promise<unknown> =>
      ipcRenderer.invoke(MODEL_SELECTION_IPC_CHANNELS.EVALUATE, selectionRequestId),
    getDecision: (selectionDecisionId: string): Promise<unknown> =>
      ipcRenderer.invoke(MODEL_SELECTION_IPC_CHANNELS.GET_DECISION, selectionDecisionId),
    listCandidates: (selectionDecisionId: string): Promise<unknown> =>
      ipcRenderer.invoke(MODEL_SELECTION_IPC_CHANNELS.LIST_CANDIDATES, selectionDecisionId),
    getFallbackRoute: (selectionDecisionId: string): Promise<unknown> =>
      ipcRenderer.invoke(MODEL_SELECTION_IPC_CHANNELS.GET_FALLBACK_ROUTE, selectionDecisionId),
    refresh: (selectionDecisionId: string): Promise<unknown> =>
      ipcRenderer.invoke(MODEL_SELECTION_IPC_CHANNELS.REFRESH, selectionDecisionId),
    acceptForGating: (selectionDecisionId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(MODEL_SELECTION_IPC_CHANNELS.ACCEPT_FOR_GATING, selectionDecisionId, expectedRevision),
    reject: (selectionDecisionId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(MODEL_SELECTION_IPC_CHANNELS.REJECT, selectionDecisionId, expectedRevision),
  }),
  authorization: Object.freeze({
    create: (planStepId: string, selectionDecisionId: string): Promise<unknown> =>
      ipcRenderer.invoke(AUTHORIZATION_IPC_CHANNELS.CREATE, planStepId, selectionDecisionId),
    listApprovals: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(AUTHORIZATION_IPC_CHANNELS.LIST_APPROVALS, query),
    getApproval: (approvalRequestId: string): Promise<unknown> =>
      ipcRenderer.invoke(AUTHORIZATION_IPC_CHANNELS.GET_APPROVAL, approvalRequestId),
    approve: (approvalRequestId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(AUTHORIZATION_IPC_CHANNELS.APPROVE, approvalRequestId, request),
    deny: (approvalRequestId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(AUTHORIZATION_IPC_CHANNELS.DENY, approvalRequestId, expectedRevision),
    revokeApproval: (approvalRequestId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(AUTHORIZATION_IPC_CHANNELS.REVOKE_APPROVAL, approvalRequestId, expectedRevision),
    getGrant: (authorizationGrantId: string): Promise<unknown> =>
      ipcRenderer.invoke(AUTHORIZATION_IPC_CHANNELS.GET_GRANT, authorizationGrantId),
    revokeGrant: (authorizationGrantId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(AUTHORIZATION_IPC_CHANNELS.REVOKE_GRANT, authorizationGrantId, expectedRevision),
    refreshGrant: (authorizationGrantId: string): Promise<unknown> =>
      ipcRenderer.invoke(AUTHORIZATION_IPC_CHANNELS.REFRESH_GRANT, authorizationGrantId),
    getPolicies: (): Promise<unknown> =>
      ipcRenderer.invoke(AUTHORIZATION_IPC_CHANNELS.GET_POLICIES),
  }),
  execution: Object.freeze({
    start: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.START, request),
    list: (planId?: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.LIST, planId),
    get: (executionRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.GET, executionRunId),
    listSteps: (executionRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.LIST_STEPS, executionRunId),
    listOutputs: (executionRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.LIST_OUTPUTS, executionRunId),
    cancel: (executionRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.CANCEL, executionRunId),
    resume: (executionRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.RESUME, executionRunId),
    terminate: (executionRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.TERMINATE, executionRunId),
    rollback: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.ROLLBACK, request),
    getRecoveryOptions: (executionRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.RECOVERY_OPTIONS, executionRunId),
    approveCheckpoint: (checkpointId: string, note?: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.APPROVE_CHECKPOINT, checkpointId, note),
    rejectCheckpoint: (checkpointId: string, note?: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.REJECT_CHECKPOINT, checkpointId, note),
    requestRevisionCheckpoint: (checkpointId: string, note?: string): Promise<unknown> =>
      ipcRenderer.invoke(EXECUTION_IPC_CHANNELS.REQUEST_REVISION_CHECKPOINT, checkpointId, note),
  }),
  observability: Object.freeze({
    listTaskHistory: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.LIST_TASK_HISTORY, query),
    getTaskHistory: (taskRequestId: string): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.GET_TASK_HISTORY, taskRequestId),
    getTrace: (traceId: string): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.GET_TRACE, traceId),
    listEvents: (traceId: string, query?: { limit?: number }): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.LIST_EVENTS, traceId, query),
    listSpans: (traceId: string): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.LIST_SPANS, traceId),
    listDecisions: (traceId: string): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.LIST_DECISIONS, traceId),
    listTransitions: (traceId: string): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.LIST_TRANSITIONS, traceId),
    getPerformanceSummary: (query?: { metric_name?: string }): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.GET_PERFORMANCE_SUMMARY, query),
    listAuditEvents: (query?: { limit?: number }): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.LIST_AUDIT_EVENTS, query),
    getRetentionPolicy: (): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.GET_RETENTION_POLICY),
    updateRetentionPolicy: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.UPDATE_RETENTION_POLICY, request),
    runRetention: (): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.RUN_RETENTION),
    exportDiagnostics: (request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.EXPORT_DIAGNOSTICS, request),
    listDiagnosticExports: (): Promise<unknown> =>
      ipcRenderer.invoke(OBSERVABILITY_IPC_CHANNELS.LIST_DIAGNOSTIC_EXPORTS),
  }),
  tools: Object.freeze({
    list: (): Promise<unknown> => ipcRenderer.invoke(TOOL_IPC_CHANNELS.LIST),
    get: (toolId: string): Promise<unknown> =>
      ipcRenderer.invoke(TOOL_IPC_CHANNELS.GET, toolId),
    listVersions: (toolId: string): Promise<unknown> =>
      ipcRenderer.invoke(TOOL_IPC_CHANNELS.LIST_VERSIONS, toolId),
    getCompatibility: (toolId: string): Promise<unknown> =>
      ipcRenderer.invoke(TOOL_IPC_CHANNELS.GET_COMPATIBILITY, toolId),
    enable: (toolId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(TOOL_IPC_CHANNELS.ENABLE, toolId, expectedRevision),
    disable: (toolId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(TOOL_IPC_CHANNELS.DISABLE, toolId, expectedRevision),
    validate: (toolId: string): Promise<unknown> =>
      ipcRenderer.invoke(TOOL_IPC_CHANNELS.VALIDATE, toolId),
    getProtocol: (): Promise<unknown> =>
      ipcRenderer.invoke(TOOL_IPC_CHANNELS.GET_PROTOCOL),
    getRegistryHealth: (): Promise<unknown> =>
      ipcRenderer.invoke(TOOL_IPC_CHANNELS.GET_REGISTRY_HEALTH),
    getInvocation: (invocationId: string): Promise<unknown> =>
      ipcRenderer.invoke(TOOL_IPC_CHANNELS.GET_INVOCATION, invocationId),
  }),
  workspaceTools: Object.freeze({
    selectRoot: (): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.SELECT_ROOT),
    registerRoot: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.REGISTER_ROOT, request),
    listRoots: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.LIST_ROOTS, query),
    getRoot: (rootId: string): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.GET_ROOT, rootId),
    validateRoot: (rootId: string): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.VALIDATE_ROOT, rootId),
    revokeRoot: (rootId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.REVOKE_ROOT, rootId, expectedRevision),
    listProposals: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.LIST_PROPOSALS, query),
    getProposal: (proposalId: string): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.GET_PROPOSAL, proposalId),
    approveProposal: (proposalId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.APPROVE_PROPOSAL, proposalId, expectedRevision),
    rejectProposal: (proposalId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.REJECT_PROPOSAL, proposalId, expectedRevision),
    listOperations: (rootId?: string): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.LIST_OPERATIONS, rootId),
    getOperation: (operationId: string): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.GET_OPERATION, operationId),
    listQuarantine: (rootId?: string): Promise<unknown> =>
      ipcRenderer.invoke(WORKSPACE_TOOL_IPC_CHANNELS.LIST_QUARANTINE, rootId),
  }),
  terminal: Object.freeze({
    listSandboxBackends: (): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.LIST_SANDBOX_BACKENDS),
    probeSandboxBackends: (): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.PROBE_SANDBOX_BACKENDS),
    listCommandProfiles: (): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.LIST_COMMAND_PROFILES),
    getCommandProfile: (profileId: string): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.GET_COMMAND_PROFILE, profileId),
    createProposal: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.CREATE_PROPOSAL, request),
    listProposals: (rootId?: string): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.LIST_PROPOSALS, rootId),
    getProposal: (proposalId: string): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.GET_PROPOSAL, proposalId),
    approveProposal: (proposalId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.APPROVE_PROPOSAL, proposalId, expectedRevision),
    rejectProposal: (proposalId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.REJECT_PROPOSAL, proposalId, expectedRevision),
    listExecutions: (rootId?: string): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.LIST_EXECUTIONS, rootId),
    getExecution: (executionId: string): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.GET_EXECUTION, executionId),
    cancelExecution: (executionId: string): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.CANCEL_EXECUTION, executionId),
    getChanges: (executionId: string): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.GET_CHANGES, executionId),
    proposeImport: (executionId: string): Promise<unknown> =>
      ipcRenderer.invoke(TERMINAL_IPC_CHANNELS.PROPOSE_IMPORT, executionId),
  }),
  git: Object.freeze({
    discoverRepositories: (workspaceRootId: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.DISCOVER_REPOSITORIES, workspaceRootId),
    listRepositories: (workspaceRootId?: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.LIST_REPOSITORIES, workspaceRootId),
    getRepository: (repositoryId: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.GET_REPOSITORY, repositoryId),
    validateRepository: (repositoryId: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.VALIDATE_REPOSITORY, repositoryId),
    revokeRepository: (repositoryId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.REVOKE_REPOSITORY, repositoryId, expectedRevision),
    getStatus: (repositoryId: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.GET_STATUS, repositoryId),
    listChanges: (repositoryId: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.LIST_CHANGES, repositoryId),
    listBranches: (repositoryId: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.LIST_BRANCHES, repositoryId),
    listHistory: (repositoryId: string, query?: { limit?: number }): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.LIST_HISTORY, repositoryId, query),
    listProposals: (repositoryId?: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.LIST_PROPOSALS, repositoryId),
    getProposal: (proposalId: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.GET_PROPOSAL, proposalId),
    approveProposal: (proposalId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.APPROVE_PROPOSAL, proposalId, expectedRevision),
    rejectProposal: (proposalId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.REJECT_PROPOSAL, proposalId, expectedRevision),
    listOperations: (repositoryId?: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.LIST_OPERATIONS, repositoryId),
    getOperation: (operationId: string): Promise<unknown> =>
      ipcRenderer.invoke(GIT_IPC_CHANNELS.GET_OPERATION, operationId),
  }),
  browser: Object.freeze({
    inspectUrl: (url: string): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.BROWSER_INSPECT_URL, url),
    listSessions: (query?: { state?: string }): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.BROWSER_LIST_SESSIONS, query),
    getSession: (sessionId: string): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.BROWSER_GET_SESSION, sessionId),
    cancelSession: (sessionId: string): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.BROWSER_CANCEL_SESSION, sessionId),
  }),
  research: Object.freeze({
    createSourceSet: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_CREATE_SOURCE_SET, request),
    listSourceSets: (query?: { project_id?: string }): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_LIST_SOURCE_SETS, query),
    getSourceSet: (sourceSetId: string): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_GET_SOURCE_SET, sourceSetId),
    archiveSourceSet: (sourceSetId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_ARCHIVE_SOURCE_SET, sourceSetId, expectedRevision),
    listSources: (sourceSetId: string): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_LIST_SOURCES, sourceSetId),
    getSource: (sourceId: string): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_GET_SOURCE, sourceId),
    listEvidence: (sourceId: string): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_LIST_EVIDENCE, sourceId),
    listCitations: (sourceSetId: string): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_LIST_CITATIONS, sourceSetId),
    getComparison: (sourceSetId: string): Promise<unknown> =>
      ipcRenderer.invoke(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_GET_COMPARISON, sourceSetId),
  }),
  productivity: Object.freeze({
    listFormats: (): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_FORMATS),
    getFormat: (formatId: string): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_FORMAT, formatId),
    inspect: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.INSPECT, request),
    listDocuments: (query?: { workspace_root_id?: string }): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_DOCUMENTS, query),
    getDocument: (documentId: string): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_DOCUMENT, documentId),
    listSpreadsheets: (query?: { workspace_root_id?: string }): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_SPREADSHEETS, query),
    getSpreadsheet: (workbookId: string): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_SPREADSHEET, workbookId),
    listEmailMessages: (): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_EMAIL_MESSAGES),
    getEmailMessage: (messageId: string): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_EMAIL_MESSAGE, messageId),
    listEmailDrafts: (): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_EMAIL_DRAFTS),
    getEmailDraft: (draftId: string): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_EMAIL_DRAFT, draftId),
    createEmailDraft: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.CREATE_EMAIL_DRAFT, request),
    updateEmailDraft: (draftId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.UPDATE_EMAIL_DRAFT, draftId, request),
    listDataProfiles: (): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_DATA_PROFILES),
    getDataProfile: (profileId: string): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_DATA_PROFILE, profileId),
    listTransformations: (): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_TRANSFORMATIONS),
    getTransformation: (transformationId: string): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_TRANSFORMATION, transformationId),
    approveTransformation: (transformationId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.APPROVE_TRANSFORMATION, transformationId, request),
    rejectTransformation: (transformationId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(PRODUCTIVITY_TOOL_IPC_CHANNELS.REJECT_TRANSFORMATION, transformationId, expectedRevision),
  }),
  extensions: Object.freeze({
    getPolicies: (): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.GET_POLICIES),
    listAudit: (query?: { limit?: number }): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.LIST_AUDIT, query),
    listQuarantine: (): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.LIST_QUARANTINE),
  }),
  mcp: Object.freeze({
    listServers: (): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_LIST_SERVERS),
    registerServer: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_REGISTER_SERVER, request),
    getServer: (serverId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_GET_SERVER, serverId),
    validateServer: (serverId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_VALIDATE_SERVER, serverId),
    connectServer: (serverId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_CONNECT_SERVER, serverId),
    disconnectServer: (serverId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_DISCONNECT_SERVER, serverId),
    enableServer: (serverId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_ENABLE_SERVER, serverId, expectedRevision),
    disableServer: (serverId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_DISABLE_SERVER, serverId, expectedRevision),
    listTools: (serverId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_LIST_TOOLS, serverId),
    listResources: (serverId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_LIST_RESOURCES, serverId),
    listPrompts: (serverId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.MCP_LIST_PROMPTS, serverId),
  }),
  plugins: Object.freeze({
    selectPackage: (): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_SELECT_PACKAGE),
    inspectPackage: (selectionToken: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_INSPECT_PACKAGE, selectionToken),
    installPackage: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_INSTALL_PACKAGE, request),
    list: (): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_LIST),
    get: (pluginId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_GET, pluginId),
    listVersions: (pluginId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_LIST_VERSIONS, pluginId),
    enable: (pluginId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_ENABLE, pluginId, request),
    disable: (pluginId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_DISABLE, pluginId, expectedRevision),
    revoke: (pluginId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_REVOKE, pluginId, request),
    update: (pluginId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_UPDATE, pluginId, request),
    uninstall: (pluginId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_UNINSTALL, pluginId, request),
    getPermissions: (pluginId: string): Promise<unknown> =>
      ipcRenderer.invoke(EXTENSION_IPC_CHANNELS.PLUGIN_GET_PERMISSIONS, pluginId),
  }),
  sessionMemory: Object.freeze({
    getSettings: (sessionId: string): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.GET_SETTINGS, sessionId),
    updateSettings: (sessionId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.UPDATE_SETTINGS, sessionId, request),
    listItems: (sessionId: string, query?: { status?: string }): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.LIST_ITEMS, sessionId, query),
    getItem: (sessionId: string, memoryItemId: string): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.GET_ITEM, sessionId, memoryItemId),
    extractCandidates: (sessionId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.EXTRACT_CANDIDATES, sessionId, request),
    listCandidates: (sessionId: string, query?: { status?: string }): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.LIST_CANDIDATES, sessionId, query),
    approveCandidate: (sessionId: string, candidateId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.APPROVE_CANDIDATE, sessionId, candidateId, request),
    rejectCandidate: (sessionId: string, candidateId: string, expectedRevision: number): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.REJECT_CANDIDATE, sessionId, candidateId, expectedRevision),
    updateItem: (sessionId: string, memoryItemId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.UPDATE_ITEM, sessionId, memoryItemId, request),
    deleteItem: (sessionId: string, memoryItemId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.DELETE_ITEM, sessionId, memoryItemId, request),
    markContradicted: (sessionId: string, memoryItemId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.MARK_CONTRADICTED, sessionId, memoryItemId, request),
    listSummaries: (sessionId: string): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.LIST_SUMMARIES, sessionId),
    createSummary: (sessionId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.CREATE_SUMMARY, sessionId, request),
    compact: (sessionId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.COMPACT, sessionId, request),
    previewContext: (sessionId: string): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.PREVIEW_CONTEXT, sessionId),
    listConflicts: (sessionId: string): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.LIST_CONFLICTS, sessionId),
    resolveConflict: (sessionId: string, conflictId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.RESOLVE_CONFLICT, sessionId, conflictId, request),
    export: (sessionId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(SESSION_MEMORY_IPC_CHANNELS.EXPORT, sessionId, request),
  }),
  longTermMemory: Object.freeze({
    getSettings: (userProfileId?: string): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.GET_SETTINGS, userProfileId),
    updateSettings: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.UPDATE_SETTINGS, request),
    listItems: (userProfileId?: string, filters?: Record<string, unknown>): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.LIST_ITEMS, userProfileId, filters),
    createItem: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.CREATE_ITEM, request),
    getItem: (longTermMemoryId: string): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.GET_ITEM, longTermMemoryId),
    updateItem: (longTermMemoryId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.UPDATE_ITEM, longTermMemoryId, request),
    archiveItem: (longTermMemoryId: string, expectedRevision?: number): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.ARCHIVE_ITEM, longTermMemoryId, expectedRevision),
    restoreItem: (longTermMemoryId: string, expectedRevision?: number): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.RESTORE_ITEM, longTermMemoryId, expectedRevision),
    deleteItem: (longTermMemoryId: string, expectedRevision?: number): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.DELETE_ITEM, longTermMemoryId, expectedRevision),
    deleteAll: (userProfileId: string, confirmPhrase: string): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.DELETE_ALL, userProfileId, confirmPhrase),
    listRevisions: (longTermMemoryId: string): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.LIST_REVISIONS, longTermMemoryId),
    listSources: (longTermMemoryId: string): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.LIST_SOURCES, longTermMemoryId),
    promoteFromSession: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.PROMOTE_FROM_SESSION, request),
    listPromotions: (userProfileId?: string): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.LIST_PROMOTIONS, userProfileId),
    listConflicts: (userProfileId?: string, resolutionState?: string): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.LIST_CONFLICTS, userProfileId, resolutionState),
    resolveConflict: (conflictId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.RESOLVE_CONFLICT, conflictId, request),
    selectContext: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.SELECT_CONTEXT, request),
    listUseRecords: (filters?: { user_profile_id?: string; session_id?: string }): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.LIST_USE_RECORDS, filters),
    exportMemories: (userProfileId?: string, exportFormat?: string): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.EXPORT, userProfileId, exportFormat),
    previewImport: (userProfileId: string, content: string, importFormat?: string): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.PREVIEW_IMPORT, userProfileId, content, importFormat),
    commitImport: (userProfileId: string, content: string, importFormat?: string): Promise<unknown> =>
      ipcRenderer.invoke(LONG_TERM_MEMORY_IPC_CHANNELS.COMMIT_IMPORT, userProfileId, content, importFormat),
  }),
  projectMemory: Object.freeze({
    getSettings: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.GET_SETTINGS, projectId),
    updateSettings: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.UPDATE_SETTINGS, projectId, request),
    listItems: (projectId: string, filters?: Record<string, unknown>): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.LIST_ITEMS, projectId, filters),
    createItem: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.CREATE_ITEM, projectId, request),
    getItem: (projectId: string, memoryId: string): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.GET_ITEM, projectId, memoryId),
    updateItem: (projectId: string, memoryId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.UPDATE_ITEM, projectId, memoryId, request),
    deleteItem: (projectId: string, memoryId: string, expectedRevision?: number): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.DELETE_ITEM, projectId, memoryId, expectedRevision),
    createPromotion: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.CREATE_PROMOTION, projectId, request),
    listPromotions: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.LIST_PROMOTIONS, projectId),
    approvePromotion: (projectId: string, promotionId: string): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.APPROVE_PROMOTION, projectId, promotionId),
    rejectPromotion: (projectId: string, promotionId: string, reason?: string): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.REJECT_PROMOTION, projectId, promotionId, reason),
    listDecisions: (projectId: string, status?: string): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.LIST_DECISIONS, projectId, status),
    createDecision: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.CREATE_DECISION, projectId, request),
    updateDecision: (projectId: string, decisionId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.UPDATE_DECISION, projectId, decisionId, request),
    listConflicts: (projectId: string, resolutionState?: string): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.LIST_CONFLICTS, projectId, resolutionState),
    resolveConflict: (projectId: string, conflictId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.RESOLVE_CONFLICT, projectId, conflictId, request),
    checkStaleness: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.CHECK_STALENESS, projectId, request),
    previewContext: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.PREVIEW_CONTEXT, projectId, request),
    listUseRecords: (projectId: string, sessionId?: string): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.LIST_USE_RECORDS, projectId, sessionId),
    exportProjectMemory: (projectId: string, exportFormat?: string): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.EXPORT, projectId, exportFormat),
    previewImport: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.PREVIEW_IMPORT, projectId, request),
    applyImport: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(PROJECT_MEMORY_IPC_CHANNELS.APPLY_IMPORT, projectId, request),
  }),
  knowledge: Object.freeze({
    listCollections: (query?: Record<string, unknown>): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.LIST_COLLECTIONS, query),
    createCollection: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.CREATE_COLLECTION, request),
    getCollection: (collectionId: string): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.GET_COLLECTION, collectionId),
    updateCollection: (collectionId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.UPDATE_COLLECTION, collectionId, request),
    archiveCollection: (collectionId: string, _expectedRevision?: number): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.ARCHIVE_COLLECTION, collectionId),
    restoreCollection: (collectionId: string, _expectedRevision?: number): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.RESTORE_COLLECTION, collectionId),
    deleteCollection: (collectionId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.DELETE_COLLECTION, collectionId, request),
    selectLocalSource: (): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.SELECT_LOCAL_SOURCE),
    registerSource: (collectionId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.REGISTER_SOURCE, collectionId, request),
    listSources: (collectionId: string, query?: Record<string, unknown>): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.LIST_SOURCES, collectionId, query),
    getSource: (sourceId: string): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.GET_SOURCE, sourceId),
    validateSource: (sourceId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.VALIDATE_SOURCE, sourceId, request ?? {}),
    ingestSource: (sourceId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.INGEST_SOURCE, sourceId, request),
    reingestSource: (sourceId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.REINGEST_SOURCE, sourceId, request),
    removeSource: (sourceId: string, _request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.REMOVE_SOURCE, sourceId),
    listRevisions: (sourceId: string): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.LIST_REVISIONS, sourceId),
    getRevision: (revisionId: string): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.GET_REVISION, revisionId),
    listSections: (revisionId: string, _query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.LIST_SECTIONS, revisionId),
    listTables: (revisionId: string, _query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.LIST_TABLES, revisionId),
    listIngestionJobs: (query?: Record<string, unknown>): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.LIST_INGESTION_JOBS, query),
    getIngestionJob: (jobId: string): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.GET_INGESTION_JOB, jobId),
    cancelIngestion: (jobId: string): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.CANCEL_INGESTION, jobId),
    exportCollection: (collectionId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(KNOWLEDGE_IPC_CHANNELS.EXPORT_COLLECTION, collectionId, request ?? {}),
    onIngestionEvent: (listener: (event: unknown) => void): (() => void) => {
      const handler = (_evt: unknown, payload: unknown) => listener(payload);
      ipcRenderer.on(KNOWLEDGE_IPC_CHANNELS.INGESTION_EVENT, handler);
      return () => ipcRenderer.removeListener(KNOWLEDGE_IPC_CHANNELS.INGESTION_EVENT, handler);
    },
  }),
  retrieval: Object.freeze({
    listChunkingProfiles: (): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.LIST_CHUNKING_PROFILES),
    listEmbeddingModels: (_query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.LIST_EMBEDDING_MODELS),
    validateEmbeddingModel: (modelId: string): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.VALIDATE_EMBEDDING_MODEL, modelId),
    listEmbeddingProfiles: (_query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.LIST_EMBEDDING_PROFILES),
    createEmbeddingProfile: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.CREATE_EMBEDDING_PROFILE, request),
    updateEmbeddingProfile: (profileId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.UPDATE_EMBEDDING_PROFILE, profileId, request),
    getCollectionIndexState: (collectionId: string): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.GET_COLLECTION_INDEX_STATE, collectionId),
    indexCollection: (collectionId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.INDEX_COLLECTION, collectionId, request ?? {}),
    rebuildCollection: (collectionId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.REBUILD_COLLECTION, collectionId, request ?? {}),
    listIndexJobs: (query?: Record<string, unknown>): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.LIST_INDEX_JOBS, query),
    getIndexJob: (jobId: string): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.GET_INDEX_JOB, jobId),
    cancelIndexJob: (jobId: string): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.CANCEL_INDEX_JOB, jobId),
    search: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.SEARCH, request),
    listHybridProfiles: (): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.LIST_HYBRID_PROFILES),
    listBenchmarks: (query?: Record<string, unknown>): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.LIST_BENCHMARKS, query),
    runBenchmark: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.RUN_BENCHMARK, request),
    getBenchmark: (benchmarkId: string): Promise<unknown> =>
      ipcRenderer.invoke(RETRIEVAL_IPC_CHANNELS.GET_BENCHMARK, benchmarkId),
    onIndexEvent: (listener: (event: unknown) => void): (() => void) => {
      const handler = (_evt: unknown, payload: unknown) => listener(payload);
      ipcRenderer.on(RETRIEVAL_IPC_CHANNELS.INDEX_EVENT, handler);
      return () => ipcRenderer.removeListener(RETRIEVAL_IPC_CHANNELS.INDEX_EVENT, handler);
    },
  }),
  rag: Object.freeze({
    getSettings: (): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.GET_SETTINGS),
    updateSettings: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.UPDATE_SETTINGS, request),
    previewContext: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.PREVIEW_CONTEXT, request),
    createRun: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.CREATE_RUN, request),
    listRuns: (query?: Record<string, unknown>): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.LIST_RUNS, query),
    getRun: (ragRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.GET_RUN, ragRunId),
    cancelRun: (ragRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.CANCEL_RUN, ragRunId),
    getEvidence: (ragRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.GET_EVIDENCE, ragRunId),
    getContext: (ragRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.GET_CONTEXT, ragRunId),
    getClaims: (ragRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.GET_CLAIMS, ragRunId),
    getCitations: (ragRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.GET_CITATIONS, ragRunId),
    getValidation: (ragRunId: string): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.GET_VALIDATION, ragRunId),
    approveExternalTransfer: (ragRunId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.APPROVE_EXTERNAL_TRANSFER, ragRunId, request),
    rejectExternalTransfer: (ragRunId: string, _expectedRevision?: number): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.REJECT_EXTERNAL_TRANSFER, ragRunId),
    exportEvidence: (ragRunId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RAG_IPC_CHANNELS.EXPORT_EVIDENCE, ragRunId, request ?? {}),
    onEvent: (listener: (event: unknown) => void): (() => void) => {
      const handler = (_evt: unknown, payload: unknown) => listener(payload);
      ipcRenderer.on(RAG_IPC_CHANNELS.EVENT, handler);
      return () => ipcRenderer.removeListener(RAG_IPC_CHANNELS.EVENT, handler);
    },
  }),
  generalAssistant: Object.freeze({
    getStatus: (): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.GET_STATUS),
    getSettings: (): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.GET_SETTINGS),
    updateSettings: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.UPDATE_SETTINGS, request),
    respond: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.RESPOND, request),
    listSessions: (): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.LIST_SESSIONS),
    listResponses: (sessionId?: string): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.LIST_RESPONSES, sessionId),
    listToolProposals: (sessionId?: string): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.LIST_TOOL_PROPOSALS, sessionId),
    approveToolProposal: (proposalId: string, reason?: string): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.APPROVE_TOOL_PROPOSAL, proposalId, reason),
    rejectToolProposal: (proposalId: string, reason?: string): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.REJECT_TOOL_PROPOSAL, proposalId, reason),
    executeToolProposal: (proposalId: string): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.EXECUTE_TOOL_PROPOSAL, proposalId),
    runEvaluation: (): Promise<unknown> =>
      ipcRenderer.invoke(GENERAL_ASSISTANT_IPC_CHANNELS.RUN_EVALUATION),
  }),
  codingAgent: Object.freeze({
    getSettings: (): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.GET_SETTINGS),
    updateSettings: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.UPDATE_SETTINGS, request),
    getStatus: (): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.GET_STATUS),
    enable: (request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.ENABLE, request ?? {}),
    disable: (expectedRevision?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.DISABLE, expectedRevision),
    createTask: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.CREATE_TASK, request),
    listTasks: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.LIST_TASKS, query),
    getTask: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.GET_TASK, taskId),
    cancelTask: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.CANCEL_TASK, taskId),
    getBaseline: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.GET_BASELINE, taskId),
    getPlan: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.GET_PLAN, taskId),
    updatePlan: (taskId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.UPDATE_PLAN, taskId, request),
    approvePlan: (taskId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.APPROVE_PLAN, taskId, request ?? {}),
    rejectPlan: (taskId: string, expectedRevision?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.REJECT_PLAN, taskId, expectedRevision),
    listChanges: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.LIST_CHANGES, taskId),
    approveChange: (taskId: string, changeId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.APPROVE_CHANGE, taskId, changeId, request ?? {}),
    rejectChange: (taskId: string, changeId: string, expectedRevision?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.REJECT_CHANGE, taskId, changeId, expectedRevision),
    listTests: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.LIST_TESTS, taskId),
    runTests: (taskId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.RUN_TESTS, taskId, request),
    getReview: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.GET_REVIEW, taskId),
    listGitProposals: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.LIST_GIT_PROPOSALS, taskId),
    getCompletionReport: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(CODING_AGENT_IPC_CHANNELS.GET_COMPLETION_REPORT, taskId),
    onEvent: (listener: (event: unknown) => void): (() => void) => {
      const handler = (_evt: unknown, payload: unknown) => listener(payload);
      ipcRenderer.on(CODING_AGENT_IPC_CHANNELS.EVENT, handler);
      return () => ipcRenderer.removeListener(CODING_AGENT_IPC_CHANNELS.EVENT, handler);
    },
  }),
  writingAgent: Object.freeze({
    getSettings: (): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.GET_SETTINGS),
    updateSettings: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.UPDATE_SETTINGS, request),
    getStatus: (): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.GET_STATUS),
    enable: (request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.ENABLE, request ?? {}),
    disable: (expectedRevision?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.DISABLE, expectedRevision),
    listProjects: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.LIST_PROJECTS, query),
    createProject: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.CREATE_PROJECT, request),
    getProject: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.GET_PROJECT, projectId),
    updateProject: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.UPDATE_PROJECT, projectId, request),
    getOutline: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.GET_OUTLINE, projectId),
    createOutline: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.CREATE_OUTLINE, projectId, request),
    updateOutline: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.UPDATE_OUTLINE, projectId, request),
    approveOutline: (projectId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.APPROVE_OUTLINE, projectId, request ?? {}),
    listDrafts: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.LIST_DRAFTS, projectId),
    createDraft: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.CREATE_DRAFT, projectId, request),
    getDraft: (draftId: string): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.GET_DRAFT, draftId),
    reviseDraft: (draftId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.REVISE_DRAFT, draftId, request),
    reviewDraft: (draftId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.REVIEW_DRAFT, draftId, request ?? {}),
    getClaims: (draftId: string): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.GET_CLAIMS, draftId),
    getCitations: (draftId: string): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.GET_CITATIONS, draftId),
    getEditorialReview: (draftId: string): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.GET_EDITORIAL_REVIEW, draftId),
    exportDraft: (draftId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.EXPORT_DRAFT, draftId, request),
    cancelTask: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(WRITING_AGENT_IPC_CHANNELS.CANCEL_TASK, taskId),
    onEvent: (listener: (event: unknown) => void): (() => void) => {
      const handler = (_evt: unknown, payload: unknown) => listener(payload);
      ipcRenderer.on(WRITING_AGENT_IPC_CHANNELS.EVENT, handler);
      return () => ipcRenderer.removeListener(WRITING_AGENT_IPC_CHANNELS.EVENT, handler);
    },
  }),
  businessAgent: Object.freeze({
    getSettings: (): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.GET_SETTINGS),
    updateSettings: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.UPDATE_SETTINGS, request),
    getStatus: (): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.GET_STATUS),
    enable: (request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.ENABLE, request ?? {}),
    disable: (expectedRevision?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.DISABLE, expectedRevision),
    listEmailDrafts: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.LIST_EMAIL_DRAFTS, query),
    createEmailDraft: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.CREATE_EMAIL_DRAFT, request),
    getEmailDraft: (draftId: string): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.GET_EMAIL_DRAFT, draftId),
    updateEmailDraft: (draftId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.UPDATE_EMAIL_DRAFT, draftId, request),
    reviewEmailDraft: (draftId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.REVIEW_EMAIL_DRAFT, draftId, request ?? {}),
    exportEmailDraft: (draftId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.EXPORT_EMAIL_DRAFT, draftId, request),
    listAgendas: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.LIST_AGENDAS, query),
    createAgenda: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.CREATE_AGENDA, request),
    listMeetingNotes: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.LIST_MEETING_NOTES, query),
    createMeetingNotes: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.CREATE_MEETING_NOTES, request),
    listActionItems: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.LIST_ACTION_ITEMS, query),
    createActionItem: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.CREATE_ACTION_ITEM, request),
    updateActionItem: (actionItemId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.UPDATE_ACTION_ITEM, actionItemId, request),
    listDocuments: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.LIST_DOCUMENTS, query),
    createDocument: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.CREATE_DOCUMENT, request),
    getDocument: (documentId: string): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.GET_DOCUMENT, documentId),
    reviewDocument: (documentId: string, request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.REVIEW_DOCUMENT, documentId, request ?? {}),
    exportDocument: (documentId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.EXPORT_DOCUMENT, documentId, request),
    cancelTask: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(BUSINESS_AGENT_IPC_CHANNELS.CANCEL_TASK, taskId),
    onEvent: (listener: (event: unknown) => void): (() => void) => {
      const handler = (_evt: unknown, payload: unknown) => listener(payload);
      ipcRenderer.on(BUSINESS_AGENT_IPC_CHANNELS.EVENT, handler);
      return () => ipcRenderer.removeListener(BUSINESS_AGENT_IPC_CHANNELS.EVENT, handler);
    },
  }),
  researchAgent: Object.freeze({
    getSettings: (): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.GET_SETTINGS),
    updateSettings: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.UPDATE_SETTINGS, request),
    getStatus: (): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.GET_STATUS),
    enable: (request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.ENABLE, request ?? {}),
    disable: (expectedRevision?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.DISABLE, expectedRevision),
    listProjects: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.LIST_PROJECTS, query),
    createProject: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.CREATE_PROJECT, request),
    getProject: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.GET_PROJECT, projectId),
    updateProject: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.UPDATE_PROJECT, projectId, request),
    getPlan: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.GET_PLAN, projectId),
    createPlan: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.CREATE_PLAN, projectId, request),
    approvePlan: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.APPROVE_PLAN, projectId),
    listSources: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.LIST_SOURCES, projectId),
    discoverSources: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.DISCOVER_SOURCES, projectId, request),
    acceptSource: (sourceId: string, reason?: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.ACCEPT_SOURCE, sourceId, reason),
    rejectSource: (sourceId: string, reason?: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.REJECT_SOURCE, sourceId, reason),
    listEvidence: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.LIST_EVIDENCE, projectId),
    listClaims: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.LIST_CLAIMS, projectId),
    listContradictions: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.LIST_CONTRADICTIONS, projectId),
    listGaps: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.LIST_GAPS, projectId),
    synthesize: (projectId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.SYNTHESIZE, projectId, request),
    listReports: (projectId: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.LIST_REPORTS, projectId),
    exportReport: (reportId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.EXPORT_REPORT, reportId, request),
    cancelTask: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(RESEARCH_AGENT_IPC_CHANNELS.CANCEL_TASK, taskId),
    onEvent: (listener: (event: unknown) => void): (() => void) => {
      const handler = (_evt: unknown, payload: unknown) => listener(payload);
      ipcRenderer.on(RESEARCH_AGENT_IPC_CHANNELS.EVENT, handler);
      return () => ipcRenderer.removeListener(RESEARCH_AGENT_IPC_CHANNELS.EVENT, handler);
    },
  }),
  marketingAgent: Object.freeze({
    getSettings: (): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.GET_SETTINGS),
    updateSettings: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.UPDATE_SETTINGS, request),
    getStatus: (): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.GET_STATUS),
    enable: (request?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.ENABLE, request ?? {}),
    disable: (expectedRevision?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.DISABLE, expectedRevision),
    listBrands: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.LIST_BRANDS, query),
    createBrand: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.CREATE_BRAND, request),
    listAudiences: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.LIST_AUDIENCES, query),
    createAudience: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.CREATE_AUDIENCE, request),
    listSeoAudits: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.LIST_SEO_AUDITS, query),
    createSeoAudit: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.CREATE_SEO_AUDIT, request),
    getSeoAudit: (auditId: string): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.GET_SEO_AUDIT, auditId),
    listKeywordPlans: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.LIST_KEYWORD_PLANS, query),
    createKeywordPlan: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.CREATE_KEYWORD_PLAN, request),
    listContentBriefs: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.LIST_CONTENT_BRIEFS, query),
    createContentBrief: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.CREATE_CONTENT_BRIEF, request),
    listCampaigns: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.LIST_CAMPAIGNS, query),
    createCampaign: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.CREATE_CAMPAIGN, request),
    listCalendars: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.LIST_CALENDARS, query),
    createCalendar: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.CREATE_CALENDAR, request),
    listAnalytics: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.LIST_ANALYTICS, query),
    createAnalytics: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.CREATE_ANALYTICS, request),
    listExperiments: (query?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.LIST_EXPERIMENTS, query),
    createExperiment: (request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.CREATE_EXPERIMENT, request),
    reviewArtifact: (artifactId: string): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.REVIEW_ARTIFACT, artifactId),
    exportArtifact: (artifactId: string, request: unknown): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.EXPORT_ARTIFACT, artifactId, request),
    cancelTask: (taskId: string): Promise<unknown> =>
      ipcRenderer.invoke(MARKETING_AGENT_IPC_CHANNELS.CANCEL_TASK, taskId),
    onEvent: (listener: (event: unknown) => void): (() => void) => {
      const handler = (_evt: unknown, payload: unknown) => listener(payload);
      ipcRenderer.on(MARKETING_AGENT_IPC_CHANNELS.EVENT, handler);
      return () => ipcRenderer.removeListener(MARKETING_AGENT_IPC_CHANNELS.EVENT, handler);
    },
  }),
  evaluation: Object.freeze({
    listSuites: (): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.LIST_SUITES),
    createSuite: (req: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.CREATE_SUITE, req),
    listCases: (q?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.LIST_CASES, q),
    createCase: (req: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.CREATE_CASE, req),
    startRun: (req: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.START_RUN, req),
    listRuns: (suiteId?: string): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.LIST_RUNS, suiteId),
    getRun: (runId: string): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.GET_RUN, runId),
    cancelRun: (runId: string): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.CANCEL_RUN, runId),
    getRoutingMatrix: (runId: string): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.GET_ROUTING_MATRIX, runId),
    getCapabilityMatrix: (): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.GET_CAPABILITY_MATRIX),
    listFindings: (q?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.LIST_FINDINGS, q),
    reviewFinding: (findingId: string, req: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.REVIEW_FINDING, findingId, req),
    waiveFinding: (findingId: string, req: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.WAIVE_FINDING, findingId, req),
    listGates: (runId?: string): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.LIST_GATES, runId),
    listComparisons: (suiteId?: string): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.LIST_COMPARISONS, suiteId),
    createComparison: (req: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.CREATE_COMPARISON, req),
    getReport: (runId: string): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.GET_REPORT, runId),
    exportReport: (runId: string, outputPath?: string): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.EXPORT_REPORT, runId, outputPath),
    getMvpReadiness: (): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.GET_MVP_READINESS),
    assessMvp: (req?: unknown): Promise<unknown> =>
      ipcRenderer.invoke(EVALUATION_IPC_CHANNELS.ASSESS_MVP, req),
  }),
});
