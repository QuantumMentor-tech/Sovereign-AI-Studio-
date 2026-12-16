import { app, ipcMain, safeStorage } from 'electron';
import { registerSecurityHandlers } from './security-policy.js';
import { registerAppIpc } from './register-app-ipc.js';
import { createMainWindow } from './create-main-window.js';
import {
  BackendLifecycleManager,
  registerBackendIpc,
  registerBackendShutdown,
} from './backend/index.js';
import { registerJobIpc } from './jobs/index.js';
import { HealthStore, HealthMonitor, registerHealthIpc } from './health/index.js';
import { registerProfileIpc } from './profile/index.js';
import { registerProjectWorkspaceIpc } from './workspaces/index.js';
import { registerRegistryIpc, clearAllTokens } from './registry/index.js';
import { registerModelDiscoveryIpc, consumeDiscoveryToken, clearDiscoveryTokens } from './model-discovery/index.js';
import { registerRuntimeIpc } from './runtime/index.js';
import { registerModelProfileIpc } from './model-profiles/index.js';
import { registerSessionIpc } from './sessions/index.js';
import { registerGenerationIpc } from './generation/index.js';
import { registerBenchmarkIpc } from './benchmarking/index.js';
import { registerProviderIpc, registerCompatibleProviderIpc } from './providers/index.js';
import { registerProviderSecurityIpc } from './providers/provider-policy-ipc.js';
import { registerTaskRoutingIpc } from './orchestration/index.js';
import { registerPlanningIpc } from './planning/index.js';
import { registerAgentRegistryIpc } from './agents/index.js';
import { registerModelSelectionIpc } from './selection/index.js';
import { registerAuthorizationIpc } from './authorization/index.js';
import { registerExecutionIpc } from './execution/index.js';
import { registerObservabilityIpc } from './observability/index.js';
import { registerToolIpc } from './tools/index.js';
import { registerWorkspaceToolIpc } from './workspaces/index.js';
import { registerTerminalIpc } from './terminal/index.js';
import { registerGitIpc } from './git/index.js';
import { registerBrowserResearchIpc } from './browser/index.js';
import { registerProductivityIpc } from './productivity/index.js';
import { registerExtensionsIpc } from './extensions/index.js';
import { registerSessionMemoryIpc, registerLongTermMemoryIpc, registerProjectMemoryIpc } from './memory/index.js';
import { registerKnowledgeIpc } from './knowledge/index.js';
import { registerRetrievalIpc } from './retrieval/index.js';
import { registerRagIpc } from './rag/index.js';
import { registerGeneralAssistantIpc, registerCodingAgentIpc, registerWritingAgentIpc, registerBusinessAgentIpc, registerResearchAgentIpc, registerMarketingAgentIpc } from './agents/index.js';
import { registerEvaluationIpc } from './evaluation/index.js';
import { ProviderSecureStorage } from './security/provider-secure-storage.js';
import { ProviderCredentialVault } from './security/provider-credential-vault.js';
import { ProviderCredentialService } from './security/provider-credential-service.js';
import { initLogWriter, writeMainLog } from './observability/log-writer.js';
import { resolveTrustedDataDir, ensureTrustedDataDir } from './database/database-data-directory.js';
import type { BrowserWindow } from 'electron';

if (process.env['NODE_ENV'] !== 'production') {
  process.env['ELECTRON_ENABLE_SECURITY_WARNINGS'] = 'true';
}

app.enableSandbox();

let mainWindow: BrowserWindow | null = null;
let cleanupIpc: (() => void) | null = null;
let cleanupBackendIpc: (() => void) | null = null;
let cleanupJobIpc: (() => void) | null = null;
let cleanupHealthIpc: (() => void) | null = null;
let cleanupProfileIpc: (() => void) | null = null;
let cleanupProjectWorkspaceIpc: (() => void) | null = null;
let cleanupRegistryIpc: (() => void) | null = null;
let backendManager: BackendLifecycleManager | null = null;
let providerVault: ProviderCredentialVault | null = null;
let healthStore: HealthStore | null = null;
let healthMonitor: HealthMonitor | null = null;

function init(): void {
  initLogWriter();
  writeMainLog('info', 'app_starting');

  registerSecurityHandlers();
  cleanupIpc = registerAppIpc();

  backendManager = new BackendLifecycleManager();
  backendManager.setDataDir(resolveTrustedDataDir());
  healthStore = new HealthStore();
  healthMonitor = new HealthMonitor(healthStore);

  app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') app.quit();
  });

  app.on('activate', () => {
    if (mainWindow === null || mainWindow.isDestroyed()) {
      mainWindow = createMainWindow();
    }
  });

  app.on('before-quit', () => {
    writeMainLog('info', 'app_quitting');
    healthMonitor?.stop();
    cleanupIpc?.();
    cleanupBackendIpc?.();
    cleanupJobIpc?.();
    cleanupHealthIpc?.();
    cleanupProfileIpc?.();
    cleanupProjectWorkspaceIpc?.();
    clearAllTokens();
    clearDiscoveryTokens();
    cleanupRegistryIpc?.();
    providerVault?.clearSessionOnlyEntries();
    healthStore?.reset();
  });
}

app.whenReady().then(() => {
  try {
    init();

    cleanupBackendIpc = registerBackendIpc(
      backendManager!,
      () => mainWindow,
    );

    cleanupJobIpc = registerJobIpc(backendManager!);

    cleanupProfileIpc = registerProfileIpc(backendManager!);
    cleanupProjectWorkspaceIpc = registerProjectWorkspaceIpc(backendManager!);
    cleanupRegistryIpc = registerRegistryIpc(backendManager!);
    const getBackendConfig = () => backendManager!.getReadyConnectionConfig();
    registerModelDiscoveryIpc(ipcMain, () => mainWindow, getBackendConfig, consumeDiscoveryToken);
    registerRuntimeIpc(ipcMain, getBackendConfig);
    registerModelProfileIpc(ipcMain, getBackendConfig);
    registerSessionIpc(ipcMain, getBackendConfig);
    registerGenerationIpc(
      ipcMain,
      getBackendConfig,
      () => mainWindow?.webContents && !mainWindow.webContents.isDestroyed()
        ? [mainWindow.webContents] : [],
    );
    registerBenchmarkIpc(ipcMain, getBackendConfig);
    registerProviderIpc(ipcMain, getBackendConfig);
    registerCompatibleProviderIpc(ipcMain, getBackendConfig);
    const secureStorage = new ProviderSecureStorage(safeStorage);
    providerVault = new ProviderCredentialVault(app.getPath('userData'), secureStorage);
    const providerCredentialService = new ProviderCredentialService(providerVault, getBackendConfig);
    registerProviderSecurityIpc(ipcMain, providerCredentialService, getBackendConfig);
    registerTaskRoutingIpc(ipcMain, getBackendConfig);
    registerPlanningIpc(ipcMain, getBackendConfig);
    registerAgentRegistryIpc(ipcMain, getBackendConfig);
    registerModelSelectionIpc(ipcMain, getBackendConfig);
    registerAuthorizationIpc(ipcMain, getBackendConfig);
    registerExecutionIpc(ipcMain, getBackendConfig);
    registerObservabilityIpc(ipcMain, getBackendConfig);
    registerToolIpc(ipcMain, getBackendConfig);
    registerWorkspaceToolIpc(ipcMain, getBackendConfig);
    registerTerminalIpc(ipcMain, getBackendConfig);
    registerGitIpc(ipcMain, getBackendConfig);
    registerBrowserResearchIpc(ipcMain, getBackendConfig);
    registerProductivityIpc(ipcMain, getBackendConfig);
    registerExtensionsIpc(ipcMain, getBackendConfig);
    registerSessionMemoryIpc(ipcMain, getBackendConfig);
    registerLongTermMemoryIpc(ipcMain, getBackendConfig);
    registerProjectMemoryIpc(ipcMain, getBackendConfig);
    registerKnowledgeIpc(ipcMain, getBackendConfig);
    registerRetrievalIpc(ipcMain, getBackendConfig);
    registerRagIpc(ipcMain, getBackendConfig);
    registerGeneralAssistantIpc(ipcMain, getBackendConfig);
    registerCodingAgentIpc(ipcMain, getBackendConfig);
    registerWritingAgentIpc(ipcMain, getBackendConfig);
    registerBusinessAgentIpc(ipcMain, getBackendConfig);
    registerResearchAgentIpc(ipcMain, getBackendConfig);
    registerMarketingAgentIpc(ipcMain, getBackendConfig);
registerEvaluationIpc(ipcMain, getBackendConfig);

    cleanupHealthIpc = registerHealthIpc(
      healthStore!,
      healthMonitor!,
      () => mainWindow?.webContents && !mainWindow.webContents.isDestroyed()
        ? [mainWindow.webContents] : [],
    );

    registerBackendShutdown(backendManager!);

    mainWindow = createMainWindow();

    void backendManager!.start().catch((err: unknown) => {
      writeMainLog('error', 'backend_start_failed', {
        error_type: err instanceof Error ? err.constructor.name : 'unknown',
      });
    });

  } catch (err) {
    writeMainLog('error', 'fatal_startup_error');
    app.exit(1);
  }
}).catch(() => {
  process.exit(1);
});
