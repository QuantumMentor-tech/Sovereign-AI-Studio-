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
      readonly backup?: {
        selectOutput(): Promise<unknown>;
        create(token: string, overwriteConfirmed: boolean): Promise<unknown>;
        selectInput(): Promise<unknown>;
        validate(token: string): Promise<unknown>;
      };
      readonly export?: {
        selectOutput(): Promise<unknown>;
        create(token: string): Promise<unknown>;
      };
      readonly import?: {
        selectInput(): Promise<unknown>;
        plan(token: string): Promise<unknown>;
        apply(token: string, conflictResolutions: unknown[]): Promise<unknown>;
      };
      readonly recovery?: {
        selectBackup(): Promise<unknown>;
        validate(token: string): Promise<unknown>;
        restore(token: string, confirmed: boolean): Promise<unknown>;
        getHistory(): Promise<unknown[]>;
      };
      readonly hardware?: {
        get(): Promise<unknown>;
        refresh(): Promise<unknown>;
      };
      readonly models?: {
        discovery: {
          selectSource(sourceKind: string): Promise<unknown>;
          start(token: string, projectId: string, workspaceId: string | null): Promise<unknown>;
          listRuns(projectId: string): Promise<unknown[]>;
          getRun(runId: string): Promise<unknown>;
          listCandidates(runId: string): Promise<unknown[]>;
          registerCandidate(candidateId: string, projectId: string, workspaceId: string | null, displayName: string | null): Promise<unknown>;
          ignoreCandidate(candidateId: string): Promise<unknown>;
          refreshSource(modelId: string): Promise<unknown>;
          getMetadata(modelId: string): Promise<unknown>;
        };
      };
      readonly runtime?: {
        listAdapters(): Promise<unknown>;
        probeAdapters(): Promise<unknown>;
        getCompatibility(modelId: string, adapterId?: string): Promise<unknown>;
        prepareModel(modelId: string, adapterId: string): Promise<unknown>;
        generateOnce(request: unknown): Promise<unknown>;
        stop(): Promise<unknown>;
        getStatus(): Promise<unknown>;
      };
      readonly modelProfiles?: {
        list(modelId: string, includeArchived?: boolean): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelProfile[]>>;
        create(modelId: string, request: import('../shared/model-profile-contracts.js').ProfileCreateRequest): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelProfile>>;
        get(profileId: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelProfile>>;
        update(profileId: string, request: import('../shared/model-profile-contracts.js').ProfileUpdateRequest): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelProfile>>;
        duplicate(profileId: string, newName: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelProfile>>;
        archive(profileId: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ProfileStatusResult>>;
        restore(profileId: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ProfileStatusResult>>;
        setDefault(profileId: string, expectedRevision: number): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ProfileDefaultResult>>;
        getCompatibility(profileId: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ProfileCompatibilityResult>>;
        recommend(modelId: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ProfileRecommendation>>;
        test(profileId: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ProfileTestQueuedResult>>;
        getVariant(modelId: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelVariant>>;
        updateVariant(modelId: string, request: import('../shared/model-profile-contracts.js').ModelVariantUpdateRequest): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelVariant>>;
        listFamilies(projectId: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelFamily[]>>;
        createFamily(request: import('../shared/model-profile-contracts.js').ModelFamilyCreateRequest): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelFamily>>;
        getFamily(familyId: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelFamily>>;
        updateFamily(familyId: string, request: import('../shared/model-profile-contracts.js').ModelFamilyUpdateRequest): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').ModelFamily>>;
        assignVariant(familyId: string, modelId: string): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').VariantAssignmentResult>>;
        getMemoryEstimate(modelId: string, contextSize: number): Promise<import('../shared/model-profile-contracts.js').ModelProfileBridgeResult<import('../shared/model-profile-contracts.js').MemoryEstimate>>;
      };
      readonly promptTemplates?: {
        list(filter?: import('../shared/prompt-template-contracts.js').PromptTemplateListFilter): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/prompt-template-contracts.js').PromptTemplateListResponse>>;
        create(request: import('../shared/prompt-template-contracts.js').PromptTemplateCreateRequest): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/prompt-template-contracts.js').PromptTemplate>>;
        get(templateId: string): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/prompt-template-contracts.js').PromptTemplate>>;
        update(templateId: string, request: import('../shared/prompt-template-contracts.js').PromptTemplateUpdateRequest): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/prompt-template-contracts.js').PromptTemplate>>;
        archive(templateId: string, expectedRevision: number): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/prompt-template-contracts.js').PromptTemplate>>;
        restore(templateId: string, expectedRevision: number): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/prompt-template-contracts.js').PromptTemplate>>;
      };
      readonly generationPresets?: {
        list(filter?: import('../shared/generation-preset-contracts.js').GenerationPresetListFilter): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/generation-preset-contracts.js').GenerationPresetListResponse>>;
        create(request: import('../shared/generation-preset-contracts.js').GenerationPresetCreateRequest): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/generation-preset-contracts.js').GenerationPreset>>;
        get(presetId: string): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/generation-preset-contracts.js').GenerationPreset>>;
        update(presetId: string, request: import('../shared/generation-preset-contracts.js').GenerationPresetUpdateRequest): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/generation-preset-contracts.js').GenerationPreset>>;
        archive(presetId: string, expectedRevision: number): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/generation-preset-contracts.js').GenerationPreset>>;
        restore(presetId: string, expectedRevision: number): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/generation-preset-contracts.js').GenerationPreset>>;
        checkCompatibility(presetId: string, request: import('../shared/generation-preset-contracts.js').PresetCompatibilityRequest): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/generation-preset-contracts.js').PresetCompatibilityResult>>;
      };
      readonly sessions?: {
        list(filter?: import('../shared/session-contracts.js').GenerationSessionListFilter): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/session-contracts.js').GenerationSessionListResponse>>;
        create(request: import('../shared/session-contracts.js').GenerationSessionCreateRequest): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/session-contracts.js').GenerationSession>>;
        get(sessionId: string): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/session-contracts.js').GenerationSession>>;
        update(sessionId: string, request: import('../shared/session-contracts.js').GenerationSessionUpdateRequest): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/session-contracts.js').GenerationSession>>;
        archive(sessionId: string, expectedRevision: number): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/session-contracts.js').GenerationSession>>;
        restore(sessionId: string, expectedRevision: number): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/session-contracts.js').GenerationSession>>;
        listMessages(sessionId: string): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/session-contracts.js').SessionMessageListResponse>>;
        previewContext(sessionId: string, request?: import('../shared/session-contracts.js').ContextPreviewRequest): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/session-contracts.js').ContextPlanResult>>;
        generate(sessionId: string, request: import('../shared/session-contracts.js').SessionGenerateRequest): Promise<import('../shared/session-contracts.js').SessionBridgeResult<import('../shared/session-contracts.js').SessionGenerateQueuedResult>>;
      };
      readonly generation?: {
        start(sessionId: string, request: import('../shared/generation-contracts.js').GenerationStartRequest): Promise<import('../shared/generation-contracts.js').GenerationBridgeResult<import('../shared/generation-contracts.js').GenerationSnapshot>>;
        get(generationRunId: string): Promise<import('../shared/generation-contracts.js').GenerationBridgeResult<import('../shared/generation-contracts.js').GenerationSnapshot>>;
        cancel(generationRunId: string): Promise<import('../shared/generation-contracts.js').GenerationBridgeResult<import('../shared/generation-contracts.js').GenerationSnapshot>>;
        onEvent(listener: (event: import('../shared/generation-contracts.js').GenerationEventEnvelope) => void): () => void;
      };
      readonly benchmarks?: {
        listSuites(): Promise<import('../shared/benchmark-contracts.js').BenchmarkBridgeResult<{ suites: import('../shared/benchmark-contracts.js').BenchmarkSuiteDefinition[] }>>;
        start(profileId: string, suite: import('../shared/benchmark-contracts.js').BenchmarkSuiteId): Promise<import('../shared/benchmark-contracts.js').BenchmarkBridgeResult<import('../shared/benchmark-contracts.js').BenchmarkStartResponse>>;
        list(query?: import('../shared/benchmark-contracts.js').BenchmarkListQuery): Promise<import('../shared/benchmark-contracts.js').BenchmarkBridgeResult<{ runs: import('../shared/benchmark-contracts.js').BenchmarkRunRecord[]; count: number }>>;
        get(runId: string): Promise<import('../shared/benchmark-contracts.js').BenchmarkBridgeResult<import('../shared/benchmark-contracts.js').BenchmarkRunDetailResponse>>;
        cancel(runId: string): Promise<import('../shared/benchmark-contracts.js').BenchmarkBridgeResult<{ benchmark_run: import('../shared/benchmark-contracts.js').BenchmarkRunRecord }>>;
        getProfileSummary(profileId: string): Promise<import('../shared/benchmark-contracts.js').BenchmarkBridgeResult<import('../shared/benchmark-contracts.js').ProfileBenchmarkSummary>>;
        getCalibrations(profileId: string): Promise<import('../shared/benchmark-contracts.js').BenchmarkBridgeResult<{ model_profile_id: string; calibrations: import('../shared/benchmark-contracts.js').ResourceCalibrationRecord[] }>>;
        refreshEstimate(profileId: string): Promise<import('../shared/benchmark-contracts.js').BenchmarkBridgeResult<import('../shared/benchmark-contracts.js').RefreshedResourceEstimateResponse>>;
        compare(runIds: string[], allowVariantComparison?: boolean): Promise<import('../shared/benchmark-contracts.js').BenchmarkBridgeResult<import('../shared/benchmark-contracts.js').BenchmarkComparisonResponse>>;
      };
      readonly providers?: {
        list(): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ providers: import('../shared/provider-contracts.js').ProviderRecord[] }>>;
        setEnabled(providerId: string, enabled: boolean): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ provider: import('../shared/provider-contracts.js').ProviderRecord }>>;
        setCredential(providerId: string, credential: string | null): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ provider: import('../shared/provider-contracts.js').ProviderRecord }>>;
        probe(providerId: string): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ probe: import('../shared/provider-contracts.js').ProviderProbeResult }>>;
        listModels(providerId: string): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ models: import('../shared/provider-contracts.js').NormalizedProviderModel[] }>>;
        refreshModels(providerId: string): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ models: import('../shared/provider-contracts.js').NormalizedProviderModel[] }>>;
        generate(providerId: string, payload: import('../shared/provider-contracts.js').ProviderGenerateRequestInput): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ response: import('../shared/provider-contracts.js').ProviderGenerateResponse }>>;
        cancel(providerId: string, requestId: string): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ cancelled: boolean }>>;
        listUsage(providerId?: string, limit?: number): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ usage: import('../shared/provider-contracts.js').ProviderUsageRecord[] }>>;
      };
      readonly compatibleProviders?: {
        list(includeArchived?: boolean): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ compatible_providers: import('../shared/compatible-provider-contracts.js').CompatibleProviderRecord[] }>>;
        create(body: import('../shared/compatible-provider-contracts.js').CompatibleProviderCreateRequest): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ compatible_provider: import('../shared/compatible-provider-contracts.js').CompatibleProviderRecord }>>;
        get(id: string): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ compatible_provider: import('../shared/compatible-provider-contracts.js').CompatibleProviderRecord }>>;
        update(id: string, body: import('../shared/compatible-provider-contracts.js').CompatibleProviderUpdateRequest): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ compatible_provider: import('../shared/compatible-provider-contracts.js').CompatibleProviderRecord }>>;
        archive(id: string): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ compatible_provider: import('../shared/compatible-provider-contracts.js').CompatibleProviderRecord }>>;
        restore(id: string): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ compatible_provider: import('../shared/compatible-provider-contracts.js').CompatibleProviderRecord }>>;
        setCredential(id: string, credential: string | null): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ compatible_provider: import('../shared/compatible-provider-contracts.js').CompatibleProviderRecord }>>;
        test(id: string): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ compatible_provider: import('../shared/compatible-provider-contracts.js').CompatibleProviderRecord }>>;
        refreshModels(id: string): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ models: import('../shared/provider-contracts.js').NormalizedProviderModel[] }>>;
        setAllowlist(id: string, enabledModelIds: string[]): Promise<import('../shared/provider-contracts.js').ProviderBridgeResult<{ compatible_provider: import('../shared/compatible-provider-contracts.js').CompatibleProviderRecord }>>;
      };
      readonly providerSecurity?: {
        getStorageStatus(): Promise<{ ok: boolean; data?: import('../shared/provider-credential-contracts.js').SecureStorageStatus; error?: string }>;
        listCredentialMetadata(): Promise<{ ok: boolean; data?: { items: import('../shared/provider-credential-contracts.js').ProviderCredentialMetadata[] }; error?: string }>;
        saveCredential(input: import('../shared/provider-credential-contracts.js').SaveProviderCredentialInput): Promise<{ ok: boolean; data?: import('../shared/provider-credential-contracts.js').SaveProviderCredentialResult; error?: string }>;
        revokeCredential(providerId: string): Promise<{ ok: boolean; data?: { revoked: boolean }; error?: string }>;
        deleteCredential(providerId: string): Promise<{ ok: boolean; data?: { deleted: boolean }; error?: string }>;
        rehydrateVault(): Promise<{ ok: boolean; data?: { activatedCount: number }; error?: string }>;
        getGatewayState(): Promise<{ ok: boolean; data?: import('../shared/provider-privacy-contracts.js').GatewaySecurityStateResponse; error?: string }>;
        updateGatewayState(body: { external_providers_enabled?: boolean; privacy_policy_state?: import('../shared/provider-privacy-contracts.js').PrivacyPolicyState; max_concurrent_global?: number; max_concurrent_per_provider?: number; max_queued_requests?: number }): Promise<{ ok: boolean; data?: import('../shared/provider-privacy-contracts.js').GatewaySecurityStateResponse; error?: string }>;
        emergencyStop(): Promise<{ ok: boolean; data?: { state: import('../shared/provider-privacy-contracts.js').ExternalGatewayState; cleared_leases: number; cancelled_requests: number }; error?: string }>;
        listConsents(providerId?: string): Promise<{ ok: boolean; data?: { items: import('../shared/provider-privacy-contracts.js').PrivacyConsentRecord[] }; error?: string }>;
        grantConsent(body: { provider_id: string; scope: import('../shared/provider-privacy-contracts.js').ConsentScope; session_id?: string | null; data_categories?: string[] }): Promise<{ ok: boolean; data?: { consent: import('../shared/provider-privacy-contracts.js').PrivacyConsentRecord }; error?: string }>;
        revokeConsent(consentId: string): Promise<{ ok: boolean; data?: { revoked: boolean }; error?: string }>;
        previewOutbound(body: Record<string, unknown>): Promise<{ ok: boolean; data?: { preview: import('../shared/provider-privacy-contracts.js').OutboundPayloadPreview }; error?: string }>;
        listUsageEvents(providerId?: string, limit?: number): Promise<{ ok: boolean; data?: { items: import('../shared/provider-usage-contracts.js').UsageEventRecord[] }; error?: string }>;
        getUsageSummary(): Promise<{ ok: boolean; data?: { summary: import('../shared/provider-usage-contracts.js').UsageSummary }; error?: string }>;
        listPricingProfiles(): Promise<{ ok: boolean; data?: { items: import('../shared/provider-usage-contracts.js').PricingProfileRecord[] }; error?: string }>;
        upsertPricingProfile(body: Record<string, unknown>): Promise<{ ok: boolean; data?: { profile: import('../shared/provider-usage-contracts.js').PricingProfileRecord }; error?: string }>;
        listBudgetPolicies(): Promise<{ ok: boolean; data?: { items: import('../shared/provider-budget-contracts.js').BudgetPolicyRecord[] }; error?: string }>;
        upsertBudgetPolicy(body: import('../shared/provider-budget-contracts.js').BudgetPolicyUpsertInput): Promise<{ ok: boolean; data?: { policy: import('../shared/provider-budget-contracts.js').BudgetPolicyRecord }; error?: string }>;
        listAuditEvents(limit?: number): Promise<{ ok: boolean; data?: { items: import('../shared/provider-privacy-contracts.js').PolicyAuditEventRecord[] }; error?: string }>;
      };
      readonly routing?: {
        createTaskRequest(request: import('../shared/task-request-contracts.js').TaskRequestCreateInput): Promise<{ ok: boolean; data?: { task_request: import('../shared/task-request-contracts.js').TaskRequestRecord }; error?: string }>;
        listTaskRequests(query?: { project_id?: string; status?: string; limit?: number }): Promise<{ ok: boolean; data?: { items: import('../shared/task-request-contracts.js').TaskRequestRecord[] }; error?: string }>;
        getTaskRequest(id: string): Promise<{ ok: boolean; data?: { task_request: import('../shared/task-request-contracts.js').TaskRequestRecord }; error?: string }>;
        classify(id: string): Promise<{ ok: boolean; data?: { classification: import('../shared/intent-classification-contracts.js').TaskClassificationRecord }; error?: string }>;
        route(id: string): Promise<{ ok: boolean; data?: { routing_decision: import('../shared/task-routing-contracts.js').RoutingDecisionRecord }; error?: string }>;
        getDecision(id: string): Promise<{ ok: boolean; data?: { routing_decision: import('../shared/task-routing-contracts.js').RoutingDecisionRecord }; error?: string }>;
        approve(id: string, expectedRevision: number): Promise<{ ok: boolean; data?: { routing_decision: import('../shared/task-routing-contracts.js').RoutingDecisionRecord }; error?: string }>;
        reject(id: string, expectedRevision: number): Promise<{ ok: boolean; data?: { routing_decision: import('../shared/task-routing-contracts.js').RoutingDecisionRecord }; error?: string }>;
        refresh(id: string): Promise<{ ok: boolean; data?: { routing_decision: import('../shared/task-routing-contracts.js').RoutingDecisionRecord }; error?: string }>;
      };
      readonly planning?: {
        createPlan(taskRequestId: string, strategy?: import('../shared/plan-contracts.js').PlanningStrategy): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord }; error?: string }>;
        listPlans(taskRequestId: string): Promise<{ ok: boolean; data?: { items: import('../shared/plan-contracts.js').ExecutionPlanRecord[] }; error?: string }>;
        getPlan(planId: string): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord }; error?: string }>;
        validatePlan(planId: string): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord; validation_result: import('../shared/plan-validation-contracts.js').ValidationResultStatus }; error?: string }>;
        simulatePlan(planId: string): Promise<{ ok: boolean; data?: { simulation: import('../shared/plan-validation-contracts.js').PlanSimulationReport }; error?: string }>;
        approvePlan(planId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord }; error?: string }>;
        rejectPlan(planId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord }; error?: string }>;
        revisePlan(planId: string): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord }; error?: string }>;
        addStep(planId: string, request: import('../shared/plan-contracts.js').PlanStepAddRequest): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord }; error?: string }>;
        updateStep(planId: string, stepId: string, request: import('../shared/plan-contracts.js').PlanStepUpdateRequest): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord }; error?: string }>;
        removeStep(planId: string, stepId: string): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord }; error?: string }>;
        addDependency(planId: string, request: import('../shared/plan-contracts.js').PlanDependencyAddRequest): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord }; error?: string }>;
        removeDependency(planId: string, dependencyId: string): Promise<{ ok: boolean; data?: { plan: import('../shared/plan-contracts.js').ExecutionPlanRecord }; error?: string }>;
      };
      readonly agents?: {
        list(): Promise<{ ok: boolean; data?: { items: import('../shared/agent-registry-contracts.js').AgentDefinitionRecord[] }; error?: string }>;
        get(agentId: string): Promise<{ ok: boolean; data?: { agent: import('../shared/agent-registry-contracts.js').AgentDefinitionRecord }; error?: string }>;
        listVersions(agentId: string): Promise<{ ok: boolean; data?: { items: import('../shared/agent-registry-contracts.js').AgentVersionRecord[] }; error?: string }>;
        getCompatibility(agentId: string): Promise<{ ok: boolean; data?: { compatibility: import('../shared/agent-registry-contracts.js').CompatibilityEvaluationRecord }; error?: string }>;
        enable(agentId: string, confirmHighRisk?: boolean): Promise<{ ok: boolean; data?: { agent: import('../shared/agent-registry-contracts.js').AgentDefinitionRecord }; error?: string }>;
        disable(agentId: string): Promise<{ ok: boolean; data?: { agent: import('../shared/agent-registry-contracts.js').AgentDefinitionRecord }; error?: string }>;
        listSkills(agentId: string): Promise<{ ok: boolean; data?: { items: import('../shared/agent-registry-contracts.js').AgentSkillAssignmentRecord[] }; error?: string }>;
        assignSkill(agentId: string, skillId: string, assignmentType?: import('../shared/agent-registry-contracts.js').AssignmentType): Promise<{ ok: boolean; data?: { assignment: import('../shared/agent-registry-contracts.js').AgentSkillAssignmentRecord }; error?: string }>;
        unassignSkill(agentId: string, skillId: string): Promise<{ ok: boolean; data?: { removed: boolean }; error?: string }>;
      };
      readonly skills?: {
        list(): Promise<{ ok: boolean; data?: { items: import('../shared/skill-manifest-contracts.js').SkillDefinitionRecord[] }; error?: string }>;
        get(skillId: string): Promise<{ ok: boolean; data?: { skill: import('../shared/skill-manifest-contracts.js').SkillDefinitionRecord }; error?: string }>;
        listVersions(skillId: string): Promise<{ ok: boolean; data?: { items: import('../shared/skill-manifest-contracts.js').SkillVersionRecord[] }; error?: string }>;
        getCompatibility(skillId: string): Promise<{ ok: boolean; data?: { compatibility: import('../shared/agent-registry-contracts.js').CompatibilityEvaluationRecord }; error?: string }>;
      };
      readonly selection?: {
        create(planStepId: string, body: import('../shared/model-selection-contracts.js').CreateSelectionRequestInput): Promise<{ ok: boolean; data?: { selection_request: import('../shared/model-selection-contracts.js').ModelSelectionRequestRecord }; error?: string }>;
        getRequest(selectionRequestId: string): Promise<{ ok: boolean; data?: { selection_request: import('../shared/model-selection-contracts.js').ModelSelectionRequestRecord }; error?: string }>;
        evaluate(selectionRequestId: string): Promise<{ ok: boolean; data?: { selection_decision: import('../shared/model-selection-contracts.js').ModelSelectionDecisionRecord }; error?: string }>;
        getDecision(selectionDecisionId: string): Promise<{ ok: boolean; data?: { selection_decision: import('../shared/model-selection-contracts.js').ModelSelectionDecisionRecord }; error?: string }>;
        listCandidates(selectionDecisionId: string): Promise<{ ok: boolean; data?: { items: import('../shared/model-selection-contracts.js').SelectionCandidateRecord[] }; error?: string }>;
        getFallbackRoute(selectionDecisionId: string): Promise<{ ok: boolean; data?: { fallback_route: import('../shared/fallback-routing-contracts.js').FallbackRouteRecord | null }; error?: string }>;
        refresh(selectionDecisionId: string): Promise<{ ok: boolean; data?: { selection_decision: import('../shared/model-selection-contracts.js').ModelSelectionDecisionRecord }; error?: string }>;
        acceptForGating(selectionDecisionId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { selection_decision: import('../shared/model-selection-contracts.js').ModelSelectionDecisionRecord }; error?: string }>;
        reject(selectionDecisionId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { selection_decision: import('../shared/model-selection-contracts.js').ModelSelectionDecisionRecord }; error?: string }>;
      };
      readonly authorization?: {
        create(planStepId: string, selectionDecisionId: string): Promise<{ ok: boolean; data?: { authorization: import('../shared/authorization-contracts.js').AuthorizationDecisionRecord }; error?: string }>;
        listApprovals(query?: { status?: string; gate_kind?: string; plan_id?: string; agent_id?: string; limit?: number }): Promise<{ ok: boolean; data?: { items: import('../shared/approval-contracts.js').ApprovalRequestRecord[] }; error?: string }>;
        getApproval(approvalRequestId: string): Promise<{ ok: boolean; data?: { approval_request: import('../shared/approval-contracts.js').ApprovalRequestRecord }; error?: string }>;
        approve(approvalRequestId: string, request: import('../shared/approval-contracts.js').ApproveApprovalInput): Promise<{ ok: boolean; data?: { approval_request: import('../shared/approval-contracts.js').ApprovalRequestRecord }; error?: string }>;
        deny(approvalRequestId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { approval_request: import('../shared/approval-contracts.js').ApprovalRequestRecord }; error?: string }>;
        revokeApproval(approvalRequestId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { approval_request: import('../shared/approval-contracts.js').ApprovalRequestRecord }; error?: string }>;
        getGrant(authorizationGrantId: string): Promise<{ ok: boolean; data?: { grant: import('../shared/authorization-contracts.js').AuthorizationGrantRecord }; error?: string }>;
        revokeGrant(authorizationGrantId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { grant: import('../shared/authorization-contracts.js').AuthorizationGrantRecord }; error?: string }>;
        refreshGrant(authorizationGrantId: string): Promise<{ ok: boolean; data?: { authorization: import('../shared/authorization-contracts.js').AuthorizationDecisionRecord }; error?: string }>;
        getPolicies(): Promise<{ ok: boolean; data?: { policies: import('../shared/permission-contracts.js').AuthorizationPolicyVersions }; error?: string }>;
      };
      execution: {
        start(request: import('../shared/execution-contracts.js').StartExecutionRequest): Promise<{ ok: boolean; data?: { execution_run: import('../shared/execution-contracts.js').ExecutionRunRecord; steps: import('../shared/execution-contracts.js').ExecutionRunStepRecord[] }; error?: string }>;
        list(planId?: string): Promise<{ ok: boolean; data?: { executions: import('../shared/execution-contracts.js').ExecutionRunRecord[] }; error?: string }>;
        get(executionRunId: string): Promise<{ ok: boolean; data?: import('../shared/execution-contracts.js').ExecutionDetailResponse; error?: string }>;
        listSteps(executionRunId: string): Promise<{ ok: boolean; data?: { steps: import('../shared/execution-contracts.js').ExecutionRunStepRecord[]; attempts: import('../shared/execution-contracts.js').ExecutionAttemptRecord[] }; error?: string }>;
        listOutputs(executionRunId: string): Promise<{ ok: boolean; data?: { outputs: import('../shared/execution-contracts.js').ExecutionStepOutputRecord[] }; error?: string }>;
        cancel(executionRunId: string): Promise<{ ok: boolean; data?: { execution_run: import('../shared/execution-contracts.js').ExecutionRunRecord }; error?: string }>;
        resume(executionRunId: string): Promise<{ ok: boolean; data?: { execution_run: import('../shared/execution-contracts.js').ExecutionRunRecord; steps: import('../shared/execution-contracts.js').ExecutionRunStepRecord[] }; error?: string }>;
        terminate(executionRunId: string): Promise<{ ok: boolean; data?: { execution_run: import('../shared/execution-contracts.js').ExecutionRunRecord }; error?: string }>;
        rollback(request: import('../shared/rollback-contracts.js').RollbackRequest): Promise<{ ok: boolean; data?: { rollback: import('../shared/rollback-contracts.js').ExecutionRollbackRecord; execution_run: import('../shared/execution-contracts.js').ExecutionRunRecord | null }; error?: string }>;
        getRecoveryOptions(executionRunId: string): Promise<{ ok: boolean; data?: { recovery_options: import('../shared/recovery-contracts.js').ExecutionRecoveryOptions }; error?: string }>;
        approveCheckpoint(checkpointId: string, note?: string): Promise<{ ok: boolean; data?: { execution_run: import('../shared/execution-contracts.js').ExecutionRunRecord }; error?: string }>;
        rejectCheckpoint(checkpointId: string, note?: string): Promise<{ ok: boolean; data?: { execution_run: import('../shared/execution-contracts.js').ExecutionRunRecord }; error?: string }>;
        requestRevisionCheckpoint(checkpointId: string, note?: string): Promise<{ ok: boolean; data?: { execution_run: import('../shared/execution-contracts.js').ExecutionRunRecord }; error?: string }>;
      };
      observability: {
        listTaskHistory(query?: import('../shared/task-history-contracts.js').TaskHistoryQuery): Promise<{ ok: boolean; data?: { items: import('../shared/task-history-contracts.js').TaskHistoryItem[] }; error?: string }>;
        getTaskHistory(taskRequestId: string): Promise<{ ok: boolean; data?: { task_history: import('../shared/task-history-contracts.js').TaskHistoryItem }; error?: string }>;
        getTrace(traceId: string): Promise<{ ok: boolean; data?: { trace: import('../shared/task-history-contracts.js').TaskHistoryItem }; error?: string }>;
        listEvents(traceId: string, query?: { limit?: number }): Promise<{ ok: boolean; data?: { events: import('../shared/trace-contracts.js').ObservabilityEventRecord[] }; error?: string }>;
        listSpans(traceId: string): Promise<{ ok: boolean; data?: { spans: import('../shared/trace-contracts.js').TraceSpanRecord[] }; error?: string }>;
        listDecisions(traceId: string): Promise<{ ok: boolean; data?: { decisions: import('../shared/decision-trace-contracts.js').DecisionTraceRecord[] }; error?: string }>;
        listTransitions(traceId: string): Promise<{ ok: boolean; data?: { transitions: import('../shared/trace-contracts.js').StateTransitionRecord[] }; error?: string }>;
        getPerformanceSummary(query?: { metric_name?: string }): Promise<{ ok: boolean; data?: import('../shared/observability-contracts.js').PerformanceSummaryResponse; error?: string }>;
        listAuditEvents(query?: { limit?: number }): Promise<{ ok: boolean; data?: { audit_events: import('../shared/observability-contracts.js').SecurityAuditEventRecord[] }; error?: string }>;
        getRetentionPolicy(): Promise<{ ok: boolean; data?: { retention_policy: import('../shared/observability-contracts.js').RetentionPolicyRecord }; error?: string }>;
        updateRetentionPolicy(request: import('../shared/observability-contracts.js').UpdateRetentionPolicyRequest): Promise<{ ok: boolean; data?: { retention_policy: import('../shared/observability-contracts.js').RetentionPolicyRecord }; error?: string }>;
        runRetention(): Promise<{ ok: boolean; data?: { retention_run: import('../shared/observability-contracts.js').RetentionRunRecord }; error?: string }>;
        exportDiagnostics(request?: import('../shared/observability-contracts.js').DiagnosticExportRequest): Promise<{ ok: boolean; data?: { export: import('../shared/observability-contracts.js').DiagnosticExportRecord; saved: boolean; cancelled: boolean }; error?: string }>;
        listDiagnosticExports(): Promise<{ ok: boolean; data?: { exports: import('../shared/observability-contracts.js').DiagnosticExportRecord[] }; error?: string }>;
      };
      tools: {
        list(): Promise<{ ok: boolean; data?: { tools: import('../shared/tool-contracts.js').ToolSummary[] }; error?: string }>;
        get(toolId: string): Promise<{ ok: boolean; data?: { tool: import('../shared/tool-contracts.js').ToolSummary }; error?: string }>;
        listVersions(toolId: string): Promise<{ ok: boolean; data?: { versions: import('../shared/tool-manifest-contracts.js').ToolVersionRecord[] }; error?: string }>;
        getCompatibility(toolId: string): Promise<{ ok: boolean; data?: { compatibility: import('../shared/tool-contracts.js').ToolCompatibilityRecord }; error?: string }>;
        enable(toolId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { tool: import('../shared/tool-contracts.js').ToolSummary }; error?: string }>;
        disable(toolId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { tool: import('../shared/tool-contracts.js').ToolSummary }; error?: string }>;
        validate(toolId: string): Promise<{ ok: boolean; data?: { validation: import('../shared/tool-contracts.js').ToolValidationRecord }; error?: string }>;
        getProtocol(): Promise<{ ok: boolean; data?: import('../shared/tool-protocol-contracts.js').ToolProtocolInfo; error?: string }>;
        getRegistryHealth(): Promise<{ ok: boolean; data?: { health: import('../shared/tool-contracts.js').ToolRegistryHealth }; error?: string }>;
        getInvocation(invocationId: string): Promise<{ ok: boolean; data?: { invocation: import('../shared/tool-contracts.js').ToolInvocationRecord }; error?: string }>;
      };
      workspaceTools: {
        selectRoot(): Promise<{ ok: boolean; data?: import('../shared/workspace-root-contracts.js').WorkspaceRootSelectionToken; cancelled?: boolean; error?: string }>;
        registerRoot(request: import('../shared/workspace-root-contracts.js').RegisterWorkspaceRootRequest): Promise<{ ok: boolean; data?: { workspace_root: import('../shared/workspace-root-contracts.js').WorkspaceRootRecord }; error?: string }>;
        listRoots(query?: { project_id?: string; workspace_id?: string }): Promise<{ ok: boolean; data?: { workspace_roots: import('../shared/workspace-root-contracts.js').WorkspaceRootRecord[] }; error?: string }>;
        getRoot(rootId: string): Promise<{ ok: boolean; data?: { workspace_root: import('../shared/workspace-root-contracts.js').WorkspaceRootRecord }; error?: string }>;
        validateRoot(rootId: string): Promise<{ ok: boolean; data?: { workspace_root: import('../shared/workspace-root-contracts.js').WorkspaceRootRecord }; error?: string }>;
        revokeRoot(rootId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { workspace_root: import('../shared/workspace-root-contracts.js').WorkspaceRootRecord }; error?: string }>;
        listProposals(query?: { workspace_root_id?: string; state?: string }): Promise<{ ok: boolean; data?: { proposals: import('../shared/workspace-change-contracts.js').ChangeProposalRecord[] }; error?: string }>;
        getProposal(proposalId: string): Promise<{ ok: boolean; data?: { proposal: import('../shared/workspace-change-contracts.js').ChangeProposalRecord }; error?: string }>;
        approveProposal(proposalId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { proposal: import('../shared/workspace-change-contracts.js').ChangeProposalRecord }; error?: string }>;
        rejectProposal(proposalId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { proposal: import('../shared/workspace-change-contracts.js').ChangeProposalRecord }; error?: string }>;
        listOperations(rootId?: string): Promise<{ ok: boolean; data?: { operations: import('../shared/workspace-change-contracts.js').ChangeOperationRecord[] }; error?: string }>;
        getOperation(operationId: string): Promise<{ ok: boolean; data?: { operation: import('../shared/workspace-change-contracts.js').ChangeOperationRecord }; error?: string }>;
        listQuarantine(rootId?: string): Promise<{ ok: boolean; data?: { quarantine_items: import('../shared/workspace-tool-contracts.js').WorkspaceQuarantineItemRecord[] }; error?: string }>;
      };
      terminal: {
        listSandboxBackends(): Promise<{ ok: boolean; data?: { backends: import('../shared/sandbox-contracts.js').SandboxBackendRecord[] }; error?: string }>;
        probeSandboxBackends(): Promise<{ ok: boolean; data?: { backends: import('../shared/sandbox-contracts.js').SandboxBackendRecord[] }; error?: string }>;
        listCommandProfiles(): Promise<{ ok: boolean; data?: { profiles: import('../shared/command-profile-contracts.js').CommandProfileRecord[] }; error?: string }>;
        getCommandProfile(profileId: string): Promise<{ ok: boolean; data?: { profile: import('../shared/command-profile-contracts.js').CommandProfileRecord }; error?: string }>;
        createProposal(request: import('../shared/terminal-contracts.js').CreateCommandProposalRequest): Promise<{ ok: boolean; data?: { proposal: import('../shared/terminal-contracts.js').CommandProposalRecord }; error?: string }>;
        listProposals(rootId?: string): Promise<{ ok: boolean; data?: { proposals: import('../shared/terminal-contracts.js').CommandProposalRecord[] }; error?: string }>;
        getProposal(proposalId: string): Promise<{ ok: boolean; data?: { proposal: import('../shared/terminal-contracts.js').CommandProposalRecord }; error?: string }>;
        approveProposal(proposalId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { proposal: import('../shared/terminal-contracts.js').CommandProposalRecord }; error?: string }>;
        rejectProposal(proposalId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { proposal: import('../shared/terminal-contracts.js').CommandProposalRecord }; error?: string }>;
        listExecutions(rootId?: string): Promise<{ ok: boolean; data?: { executions: import('../shared/terminal-contracts.js').TerminalExecutionRecord[] }; error?: string }>;
        getExecution(executionId: string): Promise<{ ok: boolean; data?: { execution: import('../shared/terminal-contracts.js').TerminalExecutionRecord }; error?: string }>;
        cancelExecution(executionId: string): Promise<{ ok: boolean; data?: { execution: import('../shared/terminal-contracts.js').TerminalExecutionRecord }; error?: string }>;
        getChanges(executionId: string): Promise<{ ok: boolean; data?: { changes: import('../shared/terminal-contracts.js').SandboxDetectedChange[]; imported_proposal_id: string | null }; error?: string }>;
        proposeImport(executionId: string): Promise<{ ok: boolean; data?: { imported_proposals: unknown[] }; error?: string }>;
      };
      git: {
        discoverRepositories(workspaceRootId: string): Promise<{ ok: boolean; data?: { repositories: import('../shared/git-repository-contracts.js').GitRepositoryRecord[] }; error?: string }>;
        listRepositories(workspaceRootId?: string): Promise<{ ok: boolean; data?: { repositories: import('../shared/git-repository-contracts.js').GitRepositoryRecord[] }; error?: string }>;
        getRepository(repositoryId: string): Promise<{ ok: boolean; data?: { repository: import('../shared/git-repository-contracts.js').GitRepositoryRecord }; error?: string }>;
        validateRepository(repositoryId: string): Promise<{ ok: boolean; data?: { repository: import('../shared/git-repository-contracts.js').GitRepositoryRecord }; error?: string }>;
        revokeRepository(repositoryId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { repository: import('../shared/git-repository-contracts.js').GitRepositoryRecord }; error?: string }>;
        getStatus(repositoryId: string): Promise<{ ok: boolean; data?: { repository: import('../shared/git-repository-contracts.js').GitRepositoryRecord; entries: import('../shared/git-contracts.js').GitStatusEntry[] }; error?: string }>;
        listChanges(repositoryId: string): Promise<{ ok: boolean; data?: { repository: import('../shared/git-repository-contracts.js').GitRepositoryRecord; entries: import('../shared/git-contracts.js').GitStatusEntry[] }; error?: string }>;
        listBranches(repositoryId: string): Promise<{ ok: boolean; data?: { branches: import('../shared/git-contracts.js').GitBranchRecord[] }; error?: string }>;
        listHistory(repositoryId: string, query?: { limit?: number }): Promise<{ ok: boolean; data?: { commits: import('../shared/git-contracts.js').GitCommitRecord[] }; error?: string }>;
        listProposals(repositoryId?: string): Promise<{ ok: boolean; data?: { proposals: import('../shared/git-proposal-contracts.js').GitProposalRecord[] }; error?: string }>;
        getProposal(proposalId: string): Promise<{ ok: boolean; data?: { proposal: import('../shared/git-proposal-contracts.js').GitProposalRecord }; error?: string }>;
        approveProposal(proposalId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { proposal: import('../shared/git-proposal-contracts.js').GitProposalRecord }; error?: string }>;
        rejectProposal(proposalId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { proposal: import('../shared/git-proposal-contracts.js').GitProposalRecord }; error?: string }>;
        listOperations(repositoryId?: string): Promise<{ ok: boolean; data?: { operations: import('../shared/git-proposal-contracts.js').GitOperationRecord[] }; error?: string }>;
        getOperation(operationId: string): Promise<{ ok: boolean; data?: { operation: import('../shared/git-proposal-contracts.js').GitOperationRecord }; error?: string }>;
      };
      browser: {
        inspectUrl(url: string): Promise<{ ok: boolean; data?: import('../shared/browser-contracts.js').UrlInspectionResult; error?: string }>;
        listSessions(query?: { state?: string }): Promise<{ ok: boolean; data?: { sessions: import('../shared/browser-contracts.js').BrowserSessionRecord[] }; error?: string }>;
        getSession(sessionId: string): Promise<{ ok: boolean; data?: { session: import('../shared/browser-contracts.js').BrowserSessionRecord }; error?: string }>;
        cancelSession(sessionId: string): Promise<{ ok: boolean; data?: { session: import('../shared/browser-contracts.js').BrowserSessionRecord }; error?: string }>;
      };
      research: {
        createSourceSet(request: import('../shared/research-source-contracts.js').CreateSourceSetRequest): Promise<{ ok: boolean; data?: { source_set: import('../shared/research-source-contracts.js').SourceSetRecord }; error?: string }>;
        listSourceSets(query?: { project_id?: string }): Promise<{ ok: boolean; data?: { source_sets: import('../shared/research-source-contracts.js').SourceSetRecord[] }; error?: string }>;
        getSourceSet(sourceSetId: string): Promise<{ ok: boolean; data?: { source_set: import('../shared/research-source-contracts.js').SourceSetRecord }; error?: string }>;
        archiveSourceSet(sourceSetId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { source_set: import('../shared/research-source-contracts.js').SourceSetRecord }; error?: string }>;
        listSources(sourceSetId: string): Promise<{ ok: boolean; data?: { sources: import('../shared/research-source-contracts.js').ResearchSourceRecord[] }; error?: string }>;
        getSource(sourceId: string): Promise<{ ok: boolean; data?: { source: import('../shared/research-source-contracts.js').ResearchSourceRecord }; error?: string }>;
        listEvidence(sourceId: string): Promise<{ ok: boolean; data?: { evidence: import('../shared/evidence-contracts.js').ResearchEvidenceRecord[] }; error?: string }>;
        listCitations(sourceSetId: string): Promise<{ ok: boolean; data?: { citations: import('../shared/citation-contracts.js').ResearchCitationRecord[] }; error?: string }>;
        getComparison(sourceSetId: string): Promise<{ ok: boolean; data?: { comparison: import('../shared/evidence-contracts.js').SourceComparisonRecord | null }; error?: string }>;
      };
      productivity: {
        listFormats(): Promise<{ ok: boolean; data?: { formats: import('../shared/productivity-tool-contracts.js').FormatCapabilityRecord[] }; error?: string }>;
        getFormat(formatId: string): Promise<{ ok: boolean; data?: { format: import('../shared/productivity-tool-contracts.js').FormatCapabilityRecord }; error?: string }>;
        inspect(request: import('../shared/productivity-tool-contracts.js').InspectProductivityRequest): Promise<{ ok: boolean; data?: { detection: unknown; category: string; record: unknown }; error?: string }>;
        listDocuments(query?: { workspace_root_id?: string }): Promise<{ ok: boolean; data?: { documents: import('../shared/document-contracts.js').DocumentRecord[] }; error?: string }>;
        getDocument(documentId: string): Promise<{ ok: boolean; data?: { document: import('../shared/document-contracts.js').DocumentRecord }; error?: string }>;
        listSpreadsheets(query?: { workspace_root_id?: string }): Promise<{ ok: boolean; data?: { spreadsheets: import('../shared/spreadsheet-contracts.js').SpreadsheetRecord[] }; error?: string }>;
        getSpreadsheet(workbookId: string): Promise<{ ok: boolean; data?: { spreadsheet: import('../shared/spreadsheet-contracts.js').SpreadsheetRecord }; error?: string }>;
        listEmailMessages(): Promise<{ ok: boolean; data?: { messages: import('../shared/email-draft-contracts.js').EmailMessageRecord[] }; error?: string }>;
        getEmailMessage(messageId: string): Promise<{ ok: boolean; data?: { message: import('../shared/email-draft-contracts.js').EmailMessageRecord }; error?: string }>;
        listEmailDrafts(): Promise<{ ok: boolean; data?: { drafts: import('../shared/email-draft-contracts.js').EmailDraftRecord[] }; error?: string }>;
        getEmailDraft(draftId: string): Promise<{ ok: boolean; data?: { draft: import('../shared/email-draft-contracts.js').EmailDraftRecord }; error?: string }>;
        createEmailDraft(request: import('../shared/email-draft-contracts.js').CreateEmailDraftRequest): Promise<{ ok: boolean; data?: { draft: import('../shared/email-draft-contracts.js').EmailDraftRecord }; error?: string }>;
        updateEmailDraft(draftId: string, request: import('../shared/email-draft-contracts.js').UpdateEmailDraftRequest): Promise<{ ok: boolean; data?: { draft: import('../shared/email-draft-contracts.js').EmailDraftRecord }; error?: string }>;
        listDataProfiles(): Promise<{ ok: boolean; data?: { profiles: import('../shared/data-profile-contracts.js').DataProfileRecord[] }; error?: string }>;
        getDataProfile(profileId: string): Promise<{ ok: boolean; data?: { profile: import('../shared/data-profile-contracts.js').DataProfileRecord }; error?: string }>;
        listTransformations(): Promise<{ ok: boolean; data?: { transformations: import('../shared/productivity-tool-contracts.js').TransformationProposalRecord[] }; error?: string }>;
        getTransformation(transformationId: string): Promise<{ ok: boolean; data?: { transformation: import('../shared/productivity-tool-contracts.js').TransformationProposalRecord }; error?: string }>;
        approveTransformation(transformationId: string, request: { expected_revision: number }): Promise<{ ok: boolean; data?: { transformation: import('../shared/productivity-tool-contracts.js').TransformationProposalRecord }; error?: string }>;
        rejectTransformation(transformationId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { transformation: import('../shared/productivity-tool-contracts.js').TransformationProposalRecord }; error?: string }>;
      };
      extensions: {
        getPolicies(): Promise<{ ok: boolean; data?: import('../shared/extension-contracts.js').ExtensionPoliciesSummary; error?: string }>;
        listAudit(query?: { limit?: number }): Promise<{ ok: boolean; data?: { events: import('../shared/extension-audit-contracts.js').ExtensionAuditEventRecord[] }; error?: string }>;
        listQuarantine(): Promise<{ ok: boolean; data?: { quarantine: import('../shared/extension-audit-contracts.js').ExtensionQuarantineRecord[] }; error?: string }>;
      };
      mcp: {
        listServers(): Promise<{ ok: boolean; data?: { servers: import('../shared/mcp-contracts.js').McpServerRecord[] }; error?: string }>;
        registerServer(request: Record<string, unknown>): Promise<{ ok: boolean; data?: { server: import('../shared/mcp-contracts.js').McpServerRecord }; error?: string }>;
        getServer(serverId: string): Promise<{ ok: boolean; data?: { server: import('../shared/mcp-contracts.js').McpServerRecord }; error?: string }>;
        validateServer(serverId: string): Promise<{ ok: boolean; data?: { server: import('../shared/mcp-contracts.js').McpServerRecord }; error?: string }>;
        connectServer(serverId: string): Promise<{ ok: boolean; data?: { server: import('../shared/mcp-contracts.js').McpServerRecord }; error?: string }>;
        disconnectServer(serverId: string): Promise<{ ok: boolean; data?: { server: import('../shared/mcp-contracts.js').McpServerRecord }; error?: string }>;
        enableServer(serverId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { server: import('../shared/mcp-contracts.js').McpServerRecord }; error?: string }>;
        disableServer(serverId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { server: import('../shared/mcp-contracts.js').McpServerRecord }; error?: string }>;
        listTools(serverId: string): Promise<{ ok: boolean; data?: { tools: import('../shared/mcp-contracts.js').McpNormalizedToolRecord[] }; error?: string }>;
        listResources(serverId: string): Promise<{ ok: boolean; data?: { resources: import('../shared/mcp-contracts.js').McpNormalizedResourceRecord[] }; error?: string }>;
        listPrompts(serverId: string): Promise<{ ok: boolean; data?: { prompts: import('../shared/mcp-contracts.js').McpNormalizedPromptRecord[] }; error?: string }>;
      };
      plugins: {
        selectPackage(): Promise<{ ok: boolean; data?: import('../shared/extension-contracts.js').PluginPackageSelection; error?: string }>;
        inspectPackage(selectionToken: string): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        installPackage(request: { selection_token: string }): Promise<{ ok: boolean; data?: { plugin: import('../shared/plugin-contracts.js').PluginPackageRecord }; error?: string }>;
        list(): Promise<{ ok: boolean; data?: { plugins: import('../shared/plugin-contracts.js').PluginPackageRecord[] }; error?: string }>;
        get(pluginId: string): Promise<{ ok: boolean; data?: { plugin: import('../shared/plugin-contracts.js').PluginPackageRecord }; error?: string }>;
        listVersions(pluginId: string): Promise<{ ok: boolean; data?: { versions: import('../shared/plugin-contracts.js').PluginVersionRecord[] }; error?: string }>;
        enable(pluginId: string, request: { expected_revision: number }): Promise<{ ok: boolean; data?: { plugin: import('../shared/plugin-contracts.js').PluginPackageRecord }; error?: string }>;
        disable(pluginId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { plugin: import('../shared/plugin-contracts.js').PluginPackageRecord }; error?: string }>;
        revoke(pluginId: string, request: { expected_revision: number }): Promise<{ ok: boolean; data?: { plugin: import('../shared/plugin-contracts.js').PluginPackageRecord }; error?: string }>;
        update(pluginId: string, request: { selection_token: string; approve_permission_expansion?: boolean }): Promise<{ ok: boolean; data?: { plugin: import('../shared/plugin-contracts.js').PluginPackageRecord }; error?: string }>;
        uninstall(pluginId: string, request: { expected_revision: number }): Promise<{ ok: boolean; data?: { plugin: import('../shared/plugin-contracts.js').PluginPackageRecord }; error?: string }>;
        getPermissions(pluginId: string): Promise<{ ok: boolean; data?: { permissions: import('../shared/extension-permission-contracts.js').ExtensionPermissionGrantRecord[] }; error?: string }>;
      };
      sessionMemory: {
        getSettings(sessionId: string): Promise<{ ok: boolean; data?: { settings: import('../shared/session-memory-contracts.js').SessionMemorySettings }; error?: string }>;
        updateSettings(sessionId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: { settings: import('../shared/session-memory-contracts.js').SessionMemorySettings }; error?: string }>;
        listItems(sessionId: string, query?: { status?: string }): Promise<{ ok: boolean; data?: { items: import('../shared/session-memory-contracts.js').SessionMemoryItemRecord[] }; error?: string }>;
        getItem(sessionId: string, memoryItemId: string): Promise<{ ok: boolean; data?: { item: import('../shared/session-memory-contracts.js').SessionMemoryItemRecord }; error?: string }>;
        extractCandidates(sessionId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: { candidates: import('../shared/session-memory-contracts.js').SessionMemoryCandidateRecord[] }; error?: string }>;
        listCandidates(sessionId: string, query?: { status?: string }): Promise<{ ok: boolean; data?: { candidates: import('../shared/session-memory-contracts.js').SessionMemoryCandidateRecord[] }; error?: string }>;
        approveCandidate(sessionId: string, candidateId: string, request: { expected_revision: number }): Promise<{ ok: boolean; data?: { item: import('../shared/session-memory-contracts.js').SessionMemoryItemRecord }; error?: string }>;
        rejectCandidate(sessionId: string, candidateId: string, expectedRevision: number): Promise<{ ok: boolean; data?: { candidate: import('../shared/session-memory-contracts.js').SessionMemoryCandidateRecord }; error?: string }>;
        updateItem(sessionId: string, memoryItemId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: { item: import('../shared/session-memory-contracts.js').SessionMemoryItemRecord }; error?: string }>;
        deleteItem(sessionId: string, memoryItemId: string, request: { expected_revision: number }): Promise<{ ok: boolean; data?: { item: import('../shared/session-memory-contracts.js').SessionMemoryItemRecord }; error?: string }>;
        markContradicted(sessionId: string, memoryItemId: string, request: { expected_revision: number }): Promise<{ ok: boolean; data?: { item: import('../shared/session-memory-contracts.js').SessionMemoryItemRecord }; error?: string }>;
        listSummaries(sessionId: string): Promise<{ ok: boolean; data?: { summaries: import('../shared/session-summary-contracts.js').SessionSummaryRecord[] }; error?: string }>;
        createSummary(sessionId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: { summary: import('../shared/session-summary-contracts.js').SessionSummaryRecord }; error?: string }>;
        compact(sessionId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: { compaction: unknown; summary: import('../shared/session-summary-contracts.js').SessionSummaryRecord }; error?: string }>;
        previewContext(sessionId: string): Promise<{ ok: boolean; data?: import('../shared/session-context-contracts.js').SessionContextPreview; error?: string }>;
        listConflicts(sessionId: string): Promise<{ ok: boolean; data?: { conflicts: import('../shared/memory-conflict-contracts.js').SessionMemoryConflictRecord[] }; error?: string }>;
        resolveConflict(sessionId: string, conflictId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: { conflict: import('../shared/memory-conflict-contracts.js').SessionMemoryConflictRecord }; error?: string }>;
        export(sessionId: string, request: { export_format: string }): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
      };
      longTermMemory: {
        getSettings(userProfileId?: string): Promise<{ ok: boolean; data?: import('../shared/long-term-memory-contracts.js').LongTermMemorySettings; error?: string }>;
        updateSettings(request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/long-term-memory-contracts.js').LongTermMemorySettings; error?: string }>;
        listItems(userProfileId?: string, filters?: Record<string, unknown>): Promise<{ ok: boolean; data?: { items: import('../shared/long-term-memory-contracts.js').LongTermMemoryItemRecord[]; count: number }; error?: string }>;
        createItem(request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/long-term-memory-contracts.js').LongTermMemoryItemRecord; error?: string }>;
        getItem(longTermMemoryId: string): Promise<{ ok: boolean; data?: import('../shared/long-term-memory-contracts.js').LongTermMemoryItemRecord; error?: string }>;
        updateItem(longTermMemoryId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/long-term-memory-contracts.js').LongTermMemoryItemRecord; error?: string }>;
        archiveItem(longTermMemoryId: string, expectedRevision?: number): Promise<{ ok: boolean; data?: import('../shared/long-term-memory-contracts.js').LongTermMemoryItemRecord; error?: string }>;
        restoreItem(longTermMemoryId: string, expectedRevision?: number): Promise<{ ok: boolean; data?: import('../shared/long-term-memory-contracts.js').LongTermMemoryItemRecord; error?: string }>;
        deleteItem(longTermMemoryId: string, expectedRevision?: number): Promise<{ ok: boolean; data?: import('../shared/long-term-memory-contracts.js').LongTermMemoryItemRecord; error?: string }>;
        deleteAll(userProfileId: string, confirmPhrase: string): Promise<{ ok: boolean; data?: { user_profile_id: string; deleted_count: number }; error?: string }>;
        listRevisions(longTermMemoryId: string): Promise<{ ok: boolean; data?: { revisions: import('../shared/long-term-memory-contracts.js').LongTermMemoryRevisionRecord[]; count: number }; error?: string }>;
        listSources(longTermMemoryId: string): Promise<{ ok: boolean; data?: { sources: Array<Record<string, unknown>>; count: number }; error?: string }>;
        promoteFromSession(request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/memory-promotion-contracts.js').PromoteFromSessionResult; error?: string }>;
        listPromotions(userProfileId?: string): Promise<{ ok: boolean; data?: { promotions: import('../shared/memory-promotion-contracts.js').LongTermMemoryPromotionRecord[]; count: number }; error?: string }>;
        listConflicts(userProfileId?: string, resolutionState?: string): Promise<{ ok: boolean; data?: { conflicts: import('../shared/long-term-memory-contracts.js').LongTermMemoryConflictRecord[]; count: number }; error?: string }>;
        resolveConflict(conflictId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/long-term-memory-contracts.js').LongTermMemoryConflictRecord; error?: string }>;
        selectContext(request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/memory-use-contracts.js').LongTermMemorySelectionResult; error?: string }>;
        listUseRecords(filters?: { user_profile_id?: string; session_id?: string }): Promise<{ ok: boolean; data?: { records: import('../shared/memory-use-contracts.js').LongTermMemoryUseRecord[]; count: number }; error?: string }>;
        exportMemories(userProfileId?: string, exportFormat?: string): Promise<{ ok: boolean; data?: { record: Record<string, unknown>; content: string }; error?: string }>;
        previewImport(userProfileId: string, content: string, importFormat?: string): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        commitImport(userProfileId: string, content: string, importFormat?: string): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
      };
      projectMemory: {
        getSettings(projectId: string): Promise<{ ok: boolean; data?: import('../shared/project-memory-contracts.js').ProjectMemorySettings; error?: string }>;
        updateSettings(projectId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/project-memory-contracts.js').ProjectMemorySettings; error?: string }>;
        listItems(projectId: string, filters?: Record<string, unknown>): Promise<{ ok: boolean; data?: { items: import('../shared/project-memory-contracts.js').ProjectMemoryItemRecord[]; count: number }; error?: string }>;
        createItem(projectId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/project-memory-contracts.js').ProjectMemoryItemRecord; error?: string }>;
        getItem(projectId: string, memoryId: string): Promise<{ ok: boolean; data?: import('../shared/project-memory-contracts.js').ProjectMemoryItemRecord; error?: string }>;
        updateItem(projectId: string, memoryId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/project-memory-contracts.js').ProjectMemoryItemRecord; error?: string }>;
        deleteItem(projectId: string, memoryId: string, expectedRevision?: number): Promise<{ ok: boolean; data?: import('../shared/project-memory-contracts.js').ProjectMemoryItemRecord; error?: string }>;
        createPromotion(projectId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        listPromotions(projectId: string): Promise<{ ok: boolean; data?: { promotions: Array<Record<string, unknown>>; count: number }; error?: string }>;
        approvePromotion(projectId: string, promotionId: string): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        rejectPromotion(projectId: string, promotionId: string, reason?: string): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        listDecisions(projectId: string, status?: string): Promise<{ ok: boolean; data?: { decisions: import('../shared/project-decision-contracts.js').ProjectArchitectureDecisionRecord[]; count: number }; error?: string }>;
        createDecision(projectId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/project-decision-contracts.js').ProjectArchitectureDecisionRecord; error?: string }>;
        updateDecision(projectId: string, decisionId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/project-decision-contracts.js').ProjectArchitectureDecisionRecord; error?: string }>;
        listConflicts(projectId: string, resolutionState?: string): Promise<{ ok: boolean; data?: { conflicts: import('../shared/project-memory-contracts.js').ProjectMemoryConflictRecord[]; count: number }; error?: string }>;
        resolveConflict(projectId: string, conflictId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/project-memory-contracts.js').ProjectMemoryConflictRecord; error?: string }>;
        checkStaleness(projectId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: { checks: import('../shared/project-memory-staleness-contracts.js').ProjectMemoryStalenessCheckRecord[]; count: number }; error?: string }>;
        previewContext(projectId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        listUseRecords(projectId: string, sessionId?: string): Promise<{ ok: boolean; data?: { records: import('../shared/project-memory-contracts.js').ProjectMemoryUseRecord[]; count: number }; error?: string }>;
        exportProjectMemory(projectId: string, exportFormat?: string): Promise<{ ok: boolean; data?: { record: Record<string, unknown>; content: string }; error?: string }>;
        previewImport(projectId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        applyImport(projectId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
      };
      knowledge: {
        listCollections(query?: Record<string, unknown>): Promise<{ ok: boolean; data?: { collections: import('../shared/knowledge-collection-contracts.js').KnowledgeCollectionRecord[]; count: number }; error?: string }>;
        createCollection(request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/knowledge-collection-contracts.js').KnowledgeCollectionRecord; error?: string }>;
        getCollection(collectionId: string): Promise<{ ok: boolean; data?: import('../shared/knowledge-collection-contracts.js').KnowledgeCollectionRecord; error?: string }>;
        updateCollection(collectionId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/knowledge-collection-contracts.js').KnowledgeCollectionRecord; error?: string }>;
        archiveCollection(collectionId: string, expectedRevision?: number): Promise<{ ok: boolean; data?: import('../shared/knowledge-collection-contracts.js').KnowledgeCollectionRecord; error?: string }>;
        restoreCollection(collectionId: string, expectedRevision?: number): Promise<{ ok: boolean; data?: import('../shared/knowledge-collection-contracts.js').KnowledgeCollectionRecord; error?: string }>;
        deleteCollection(collectionId: string, request: { confirm: boolean }): Promise<{ ok: boolean; data?: import('../shared/knowledge-collection-contracts.js').KnowledgeCollectionRecord; error?: string }>;
        selectLocalSource(): Promise<{ ok: boolean; data?: import('../shared/knowledge-source-contracts.js').LocalSourceSelectionToken | null; error?: string }>;
        registerSource(collectionId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: { source: import('../shared/knowledge-source-contracts.js').KnowledgeSourceRecord; validation: Record<string, unknown> }; error?: string }>;
        listSources(collectionId: string, query?: Record<string, unknown>): Promise<{ ok: boolean; data?: { sources: import('../shared/knowledge-source-contracts.js').KnowledgeSourceRecord[]; count: number }; error?: string }>;
        getSource(sourceId: string): Promise<{ ok: boolean; data?: import('../shared/knowledge-source-contracts.js').KnowledgeSourceRecord; error?: string }>;
        validateSource(sourceId: string, request?: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        ingestSource(sourceId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: { job: import('../shared/knowledge-ingestion-contracts.js').IngestionJobRecord; revision: import('../shared/knowledge-revision-contracts.js').KnowledgeRevisionRecord | null; source: import('../shared/knowledge-source-contracts.js').KnowledgeSourceRecord }; error?: string }>;
        reingestSource(sourceId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        removeSource(sourceId: string, request?: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/knowledge-source-contracts.js').KnowledgeSourceRecord; error?: string }>;
        listRevisions(sourceId: string): Promise<{ ok: boolean; data?: { revisions: import('../shared/knowledge-revision-contracts.js').KnowledgeRevisionRecord[]; count: number }; error?: string }>;
        getRevision(revisionId: string): Promise<{ ok: boolean; data?: import('../shared/knowledge-revision-contracts.js').KnowledgeRevisionRecord; error?: string }>;
        listSections(revisionId: string, query?: unknown): Promise<{ ok: boolean; data?: { sections: import('../shared/knowledge-revision-contracts.js').KnowledgeSectionRecord[]; count: number }; error?: string }>;
        listTables(revisionId: string, query?: unknown): Promise<{ ok: boolean; data?: { tables: import('../shared/knowledge-revision-contracts.js').KnowledgeTableRecord[]; count: number }; error?: string }>;
        listIngestionJobs(query?: Record<string, unknown>): Promise<{ ok: boolean; data?: { jobs: import('../shared/knowledge-ingestion-contracts.js').IngestionJobRecord[]; count: number }; error?: string }>;
        getIngestionJob(jobId: string): Promise<{ ok: boolean; data?: import('../shared/knowledge-ingestion-contracts.js').IngestionJobRecord; error?: string }>;
        cancelIngestion(jobId: string): Promise<{ ok: boolean; data?: import('../shared/knowledge-ingestion-contracts.js').IngestionJobRecord; error?: string }>;
        exportCollection(collectionId: string, request?: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        onIngestionEvent(listener: (event: unknown) => void): () => void;
      };
      retrieval: {
        listChunkingProfiles(): Promise<{ ok: boolean; data?: { profiles: import('../shared/retrieval-contracts.js').ChunkingProfileRecord[]; count: number }; error?: string }>;
        listEmbeddingModels(query?: unknown): Promise<{ ok: boolean; data?: { models: import('../shared/embedding-contracts.js').EmbeddingModelRecord[]; count: number }; error?: string }>;
        validateEmbeddingModel(modelId: string): Promise<{ ok: boolean; data?: { model: import('../shared/embedding-contracts.js').EmbeddingModelRecord; validation: Record<string, unknown> }; error?: string }>;
        listEmbeddingProfiles(query?: unknown): Promise<{ ok: boolean; data?: { profiles: import('../shared/embedding-contracts.js').EmbeddingProfileRecord[]; count: number }; error?: string }>;
        createEmbeddingProfile(request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/embedding-contracts.js').EmbeddingProfileRecord; error?: string }>;
        updateEmbeddingProfile(profileId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/embedding-contracts.js').EmbeddingProfileRecord; error?: string }>;
        getCollectionIndexState(collectionId: string): Promise<{ ok: boolean; data?: import('../shared/indexing-contracts.js').CollectionIndexStateRecord; error?: string }>;
        indexCollection(collectionId: string, request?: Record<string, unknown>): Promise<{ ok: boolean; data?: { job: import('../shared/indexing-contracts.js').RetrievalIndexJobRecord; index_state: import('../shared/indexing-contracts.js').CollectionIndexStateRecord }; error?: string }>;
        rebuildCollection(collectionId: string, request?: Record<string, unknown>): Promise<{ ok: boolean; data?: { job: import('../shared/indexing-contracts.js').RetrievalIndexJobRecord; index_state: import('../shared/indexing-contracts.js').CollectionIndexStateRecord }; error?: string }>;
        listIndexJobs(query?: Record<string, unknown>): Promise<{ ok: boolean; data?: { jobs: import('../shared/indexing-contracts.js').RetrievalIndexJobRecord[]; count: number }; error?: string }>;
        getIndexJob(jobId: string): Promise<{ ok: boolean; data?: import('../shared/indexing-contracts.js').RetrievalIndexJobRecord; error?: string }>;
        cancelIndexJob(jobId: string): Promise<{ ok: boolean; data?: import('../shared/indexing-contracts.js').RetrievalIndexJobRecord; error?: string }>;
        search(request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/search-result-contracts.js').SearchResponsePayload; error?: string }>;
        listHybridProfiles(): Promise<{ ok: boolean; data?: { profiles: import('../shared/retrieval-contracts.js').HybridSearchProfileRecord[]; count: number }; error?: string }>;
        listBenchmarks(query?: Record<string, unknown>): Promise<{ ok: boolean; data?: { benchmarks: import('../shared/retrieval-benchmark-contracts.js').RetrievalBenchmarkRecord[]; count: number }; error?: string }>;
        runBenchmark(request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/retrieval-benchmark-contracts.js').RetrievalBenchmarkRecord; error?: string }>;
        getBenchmark(benchmarkId: string): Promise<{ ok: boolean; data?: import('../shared/retrieval-benchmark-contracts.js').RetrievalBenchmarkRecord; error?: string }>;
        onIndexEvent(listener: (event: unknown) => void): () => void;
      };
      rag: {
        getSettings(): Promise<{ ok: boolean; data?: import('../shared/rag-contracts.js').RagSettings; error?: string }>;
        updateSettings(request: Record<string, unknown>): Promise<{ ok: boolean; data?: import('../shared/rag-contracts.js').RagSettings; error?: string }>;
        previewContext(request: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        createRun(request: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        listRuns(query?: Record<string, unknown>): Promise<{ ok: boolean; data?: { runs: import('../shared/rag-contracts.js').RagRunRecord[]; count: number }; error?: string }>;
        getRun(ragRunId: string): Promise<{ ok: boolean; data?: import('../shared/rag-contracts.js').RagRunRecord; error?: string }>;
        cancelRun(ragRunId: string): Promise<{ ok: boolean; data?: import('../shared/rag-contracts.js').RagRunRecord; error?: string }>;
        getEvidence(ragRunId: string): Promise<{ ok: boolean; data?: { evidence: import('../shared/rag-evidence-contracts.js').RagEvidenceBlockRecord[]; count: number }; error?: string }>;
        getContext(ragRunId: string): Promise<{ ok: boolean; data?: { context_blocks: import('../shared/rag-context-contracts.js').RagContextBlockRecord[]; count: number }; error?: string }>;
        getClaims(ragRunId: string): Promise<{ ok: boolean; data?: { claims: import('../shared/rag-citation-contracts.js').RagClaimRecord[]; count: number }; error?: string }>;
        getCitations(ragRunId: string): Promise<{ ok: boolean; data?: { citations: import('../shared/rag-citation-contracts.js').RagCitationRecord[]; count: number }; error?: string }>;
        getValidation(ragRunId: string): Promise<{ ok: boolean; data?: import('../shared/rag-citation-contracts.js').RagValidationRecord; error?: string }>;
        approveExternalTransfer(ragRunId: string, request: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        rejectExternalTransfer(ragRunId: string, expectedRevision?: number): Promise<{ ok: boolean; data?: import('../shared/rag-contracts.js').RagRunRecord; error?: string }>;
        exportEvidence(ragRunId: string, request?: Record<string, unknown>): Promise<{ ok: boolean; data?: Record<string, unknown>; error?: string }>;
        onEvent(listener: (event: unknown) => void): () => void;
      };
      generalAssistant: {
        getStatus: () => Promise<unknown>;
        getSettings: () => Promise<unknown>;
        updateSettings: (request: unknown) => Promise<unknown>;
        respond: (request: unknown) => Promise<unknown>;
        listSessions: () => Promise<unknown>;
        listResponses: (sessionId?: string) => Promise<unknown>;
        listToolProposals: (sessionId?: string) => Promise<unknown>;
        approveToolProposal: (proposalId: string, reason?: string) => Promise<unknown>;
        rejectToolProposal: (proposalId: string, reason?: string) => Promise<unknown>;
        executeToolProposal: (proposalId: string) => Promise<unknown>;
        runEvaluation: () => Promise<unknown>;
      };
      codingAgent: {
        getSettings: () => Promise<unknown>;
        updateSettings: (request: unknown) => Promise<unknown>;
        getStatus: () => Promise<unknown>;
        enable: (request?: unknown) => Promise<unknown>;
        disable: (expectedRevision?: unknown) => Promise<unknown>;
        createTask: (request: unknown) => Promise<unknown>;
        listTasks: (query?: unknown) => Promise<unknown>;
        getTask: (taskId: string) => Promise<unknown>;
        cancelTask: (taskId: string) => Promise<unknown>;
        getBaseline: (taskId: string) => Promise<unknown>;
        getPlan: (taskId: string) => Promise<unknown>;
        updatePlan: (taskId: string, request: unknown) => Promise<unknown>;
        approvePlan: (taskId: string, request?: unknown) => Promise<unknown>;
        rejectPlan: (taskId: string, expectedRevision?: unknown) => Promise<unknown>;
        listChanges: (taskId: string) => Promise<unknown>;
        approveChange: (taskId: string, changeId: string, request?: unknown) => Promise<unknown>;
        rejectChange: (taskId: string, changeId: string, expectedRevision?: unknown) => Promise<unknown>;
        listTests: (taskId: string) => Promise<unknown>;
        runTests: (taskId: string, request: unknown) => Promise<unknown>;
        getReview: (taskId: string) => Promise<unknown>;
        listGitProposals: (taskId: string) => Promise<unknown>;
        getCompletionReport: (taskId: string) => Promise<unknown>;
        onEvent: (listener: (event: unknown) => void) => () => void;
      };
      writingAgent: {
        getSettings: () => Promise<unknown>;
        updateSettings: (request: unknown) => Promise<unknown>;
        getStatus: () => Promise<unknown>;
        enable: (request?: unknown) => Promise<unknown>;
        disable: (expectedRevision?: unknown) => Promise<unknown>;
        listProjects: (query?: unknown) => Promise<unknown>;
        createProject: (request: unknown) => Promise<unknown>;
        getProject: (projectId: string) => Promise<unknown>;
        updateProject: (projectId: string, request: unknown) => Promise<unknown>;
        getOutline: (projectId: string) => Promise<unknown>;
        createOutline: (projectId: string, request: unknown) => Promise<unknown>;
        updateOutline: (projectId: string, request: unknown) => Promise<unknown>;
        approveOutline: (projectId: string, request?: unknown) => Promise<unknown>;
        listDrafts: (projectId: string) => Promise<unknown>;
        createDraft: (projectId: string, request: unknown) => Promise<unknown>;
        getDraft: (draftId: string) => Promise<unknown>;
        reviseDraft: (draftId: string, request: unknown) => Promise<unknown>;
        reviewDraft: (draftId: string, request?: unknown) => Promise<unknown>;
        getClaims: (draftId: string) => Promise<unknown>;
        getCitations: (draftId: string) => Promise<unknown>;
        getEditorialReview: (draftId: string) => Promise<unknown>;
        exportDraft: (draftId: string, request: unknown) => Promise<unknown>;
        cancelTask: (taskId: string) => Promise<unknown>;
        onEvent: (listener: (event: unknown) => void) => () => void;
      };
      businessAgent: {
        getSettings: () => Promise<unknown>;
        updateSettings: (request: unknown) => Promise<unknown>;
        getStatus: () => Promise<unknown>;
        enable: (request?: unknown) => Promise<unknown>;
        disable: (expectedRevision?: unknown) => Promise<unknown>;
        listEmailDrafts: (query?: unknown) => Promise<unknown>;
        createEmailDraft: (request: unknown) => Promise<unknown>;
        getEmailDraft: (draftId: string) => Promise<unknown>;
        updateEmailDraft: (draftId: string, request: unknown) => Promise<unknown>;
        reviewEmailDraft: (draftId: string, request?: unknown) => Promise<unknown>;
        exportEmailDraft: (draftId: string, request: unknown) => Promise<unknown>;
        listAgendas: (query?: unknown) => Promise<unknown>;
        createAgenda: (request: unknown) => Promise<unknown>;
        listMeetingNotes: (query?: unknown) => Promise<unknown>;
        createMeetingNotes: (request: unknown) => Promise<unknown>;
        listActionItems: (query?: unknown) => Promise<unknown>;
        createActionItem: (request: unknown) => Promise<unknown>;
        updateActionItem: (actionItemId: string, request: unknown) => Promise<unknown>;
        listDocuments: (query?: unknown) => Promise<unknown>;
        createDocument: (request: unknown) => Promise<unknown>;
        getDocument: (documentId: string) => Promise<unknown>;
        reviewDocument: (documentId: string, request?: unknown) => Promise<unknown>;
        exportDocument: (documentId: string, request: unknown) => Promise<unknown>;
        cancelTask: (taskId: string) => Promise<unknown>;
        onEvent: (listener: (event: unknown) => void) => () => void;
      };
      researchAgent: {
        getSettings: () => Promise<unknown>;
        updateSettings: (request: unknown) => Promise<unknown>;
        getStatus: () => Promise<unknown>;
        enable: (request?: unknown) => Promise<unknown>;
        disable: (expectedRevision?: unknown) => Promise<unknown>;
        listProjects: (query?: unknown) => Promise<unknown>;
        createProject: (request: unknown) => Promise<unknown>;
        getProject: (projectId: string) => Promise<unknown>;
        updateProject: (projectId: string, request: unknown) => Promise<unknown>;
        getPlan: (projectId: string) => Promise<unknown>;
        createPlan: (projectId: string, request: unknown) => Promise<unknown>;
        approvePlan: (projectId: string) => Promise<unknown>;
        listSources: (projectId: string) => Promise<unknown>;
        discoverSources: (projectId: string, request: unknown) => Promise<unknown>;
        acceptSource: (sourceId: string, reason?: string) => Promise<unknown>;
        rejectSource: (sourceId: string, reason?: string) => Promise<unknown>;
        listEvidence: (projectId: string) => Promise<unknown>;
        listClaims: (projectId: string) => Promise<unknown>;
        listContradictions: (projectId: string) => Promise<unknown>;
        listGaps: (projectId: string) => Promise<unknown>;
        synthesize: (projectId: string, request: unknown) => Promise<unknown>;
        listReports: (projectId: string) => Promise<unknown>;
        exportReport: (reportId: string, request: unknown) => Promise<unknown>;
        cancelTask: (taskId: string) => Promise<unknown>;
        onEvent: (listener: (event: unknown) => void) => () => void;
      };
      marketingAgent: {
        getSettings: () => Promise<unknown>;
        updateSettings: (request: unknown) => Promise<unknown>;
        getStatus: () => Promise<unknown>;
        enable: (request?: unknown) => Promise<unknown>;
        disable: (expectedRevision?: unknown) => Promise<unknown>;
        listBrands: (query?: unknown) => Promise<unknown>;
        createBrand: (request: unknown) => Promise<unknown>;
        listAudiences: (query?: unknown) => Promise<unknown>;
        createAudience: (request: unknown) => Promise<unknown>;
        listSeoAudits: (query?: unknown) => Promise<unknown>;
        createSeoAudit: (request: unknown) => Promise<unknown>;
        getSeoAudit: (auditId: string) => Promise<unknown>;
        listKeywordPlans: (query?: unknown) => Promise<unknown>;
        createKeywordPlan: (request: unknown) => Promise<unknown>;
        listContentBriefs: (query?: unknown) => Promise<unknown>;
        createContentBrief: (request: unknown) => Promise<unknown>;
        listCampaigns: (query?: unknown) => Promise<unknown>;
        createCampaign: (request: unknown) => Promise<unknown>;
        listCalendars: (query?: unknown) => Promise<unknown>;
        createCalendar: (request: unknown) => Promise<unknown>;
        listAnalytics: (query?: unknown) => Promise<unknown>;
        createAnalytics: (request: unknown) => Promise<unknown>;
        listExperiments: (query?: unknown) => Promise<unknown>;
        createExperiment: (request: unknown) => Promise<unknown>;
        reviewArtifact: (artifactId: string) => Promise<unknown>;
        exportArtifact: (artifactId: string, request: unknown) => Promise<unknown>;
        cancelTask: (taskId: string) => Promise<unknown>;
        onEvent: (listener: (event: unknown) => void) => () => void;
      };
      evaluation: {
        listSuites: () => Promise<unknown>;
        createSuite: (req: unknown) => Promise<unknown>;
        listCases: (q?: unknown) => Promise<unknown>;
        createCase: (req: unknown) => Promise<unknown>;
        startRun: (req: unknown) => Promise<unknown>;
        listRuns: (suiteId?: string) => Promise<unknown>;
        getRun: (runId: string) => Promise<unknown>;
        cancelRun: (runId: string) => Promise<unknown>;
        getRoutingMatrix: (runId: string) => Promise<unknown>;
        getCapabilityMatrix: () => Promise<unknown>;
        listFindings: (q?: unknown) => Promise<unknown>;
        reviewFinding: (findingId: string, req: unknown) => Promise<unknown>;
        waiveFinding: (findingId: string, req: unknown) => Promise<unknown>;
        listGates: (runId?: string) => Promise<unknown>;
        listComparisons: (suiteId?: string) => Promise<unknown>;
        createComparison: (req: unknown) => Promise<unknown>;
        getReport: (runId: string) => Promise<unknown>;
        exportReport: (runId: string, outputPath?: string) => Promise<unknown>;
        getMvpReadiness: () => Promise<unknown>;
        assessMvp: (req?: unknown) => Promise<unknown>;
      };
    };
  }
}
