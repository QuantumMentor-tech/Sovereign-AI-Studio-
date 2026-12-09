/**
 * Workspace context — Step 27.
 * Manages active project/workspace selection and project list.
 * No filesystem, no shell, no browser storage.
 */
import {
  createContext, useCallback, useContext, useEffect, useState,
  type ReactElement, type ReactNode,
} from 'react';
import type { ProjectSnapshot, ProjectListResponse } from '../../shared/project-contracts.js';
import type { WorkspaceSnapshot, WorkspaceListResponse, WorkspaceSelectionSnapshot } from '../../shared/workspace-contracts.js';
import { useBackendStatus } from '../backend/backend-context.js';

interface WorkspaceContextValue {
  readonly projects: readonly ProjectSnapshot[];
  readonly workspaces: readonly WorkspaceSnapshot[];
  readonly selection: WorkspaceSelectionSnapshot | null;
  readonly isLoading: boolean;
  readonly loadProjects: (status?: string) => void;
  readonly loadWorkspaces: (projectId: string, status?: string) => void;
  readonly refresh: () => void;
}

const WorkspaceContext = createContext<WorkspaceContextValue | null>(null);

export function WorkspaceProvider({ children }: { children: ReactNode }): ReactElement {
  const [projects, setProjects] = useState<readonly ProjectSnapshot[]>([]);
  const [workspaces, setWorkspaces] = useState<readonly WorkspaceSnapshot[]>([]);
  const [selection, setSelection] = useState<WorkspaceSelectionSnapshot | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const { status: backendStatus } = useBackendStatus();

  const isReady = backendStatus.status === 'ready' || backendStatus.status === 'degraded';

  const loadProjects = useCallback((status?: string) => {
    if (!isReady) return;
    setIsLoading(true);
    void window.sovereign?.projects?.list({
      limit: 50,
      ...(status !== undefined ? { status } : {}),
    }).then((result) => {
      if (result) setProjects(result.projects);
    }).catch(() => {}).finally(() => setIsLoading(false));
  }, [isReady]);

  const loadWorkspaces = useCallback((projectId: string, status?: string) => {
    if (!isReady) return;
    void window.sovereign?.workspaces?.list(projectId, {
      limit: 50,
      ...(status !== undefined ? { status } : {}),
    }).then((result) => {
      if (result) setWorkspaces(result.workspaces);
    }).catch(() => {});
  }, [isReady]);

  const loadSelection = useCallback(() => {
    if (!isReady) return;
    void window.sovereign?.workspaces?.getSelection().then((sel) => {
      if (sel) setSelection(sel);
    }).catch(() => {});
  }, [isReady]);

  const refresh = useCallback(() => {
    loadProjects('active');
    loadSelection();
  }, [loadProjects, loadSelection]);

  useEffect(() => {
    if (isReady) {
      loadProjects('active');
      loadSelection();
    } else {
      setProjects([]);
      setWorkspaces([]);
      setSelection(null);
    }
  }, [backendStatus.status]);

  return (
    <WorkspaceContext.Provider value={{
      projects, workspaces, selection, isLoading,
      loadProjects, loadWorkspaces, refresh,
    }}>
      {children}
    </WorkspaceContext.Provider>
  );
}

export function useWorkspace(): WorkspaceContextValue {
  const ctx = useContext(WorkspaceContext);
  if (ctx === null) throw new Error('useWorkspace must be used within WorkspaceProvider');
  return ctx;
}
