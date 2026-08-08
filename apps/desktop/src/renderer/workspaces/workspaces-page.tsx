/**
 * Workspaces page — Step 27.
 * Project management, workspace management, active selection.
 * No filesystem. One page heading. Accessible.
 */
import {
  useCallback, useEffect, useState, type ReactElement,
} from 'react';
import { Stack, Button, Alert } from '@sovereign/design-system';
import { WorkspaceProvider, useWorkspace } from './workspace-context.js';
import { ProjectListPanel } from './project-list-panel.js';
import { ProjectDetailPanel } from './project-detail-panel.js';
import { WorkspaceListPanel } from './workspace-list-panel.js';
import { WorkspaceDetailPanel } from './workspace-detail-panel.js';
import { ProjectForm } from './project-form.js';
import { WorkspaceForm } from './workspace-form.js';
import { AccessibilityLiveRegion } from '../accessibility/accessibility-live-region.js';
import type { ProjectSnapshot } from '../../shared/project-contracts.js';
import type { WorkspaceSnapshot } from '../../shared/workspace-contracts.js';

function WorkspacesContent(): ReactElement {
  const { projects, workspaces, selection, isLoading, loadProjects, loadWorkspaces, refresh } = useWorkspace();
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null);
  const [selectedWorkspaceId, setSelectedWorkspaceId] = useState<string | null>(null);
  const [showProjectForm, setShowProjectForm] = useState(false);
  const [showWorkspaceForm, setShowWorkspaceForm] = useState(false);
  const [announcement, setAnnouncement] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'active' | 'archived' | ''>('active');

  const selectedProject: ProjectSnapshot | null = projects.find(p => p.project_id === selectedProjectId) ?? null;
  const selectedWorkspace: WorkspaceSnapshot | null = workspaces.find(w => w.workspace_id === selectedWorkspaceId) ?? null;

  const activeProject = selection?.active_project_id
    ? projects.find(p => p.project_id === selection.active_project_id) ?? null
    : null;
  const activeWorkspace = selection?.active_workspace_id
    ? workspaces.find(w => w.workspace_id === selection.active_workspace_id) ?? null
    : null;

  useEffect(() => {
    if (selectedProjectId) {
      loadWorkspaces(selectedProjectId, statusFilter || undefined);
    }
  }, [selectedProjectId, statusFilter]);

  const handleProjectSelect = useCallback((id: string) => {
    setSelectedProjectId(id);
    setSelectedWorkspaceId(null);
  }, []);

  const handleWorkspaceSelect = useCallback(async (workspaceId: string) => {
    if (!selectedProjectId) return;
    const ws = workspaces.find(w => w.workspace_id === workspaceId);
    if (!ws || ws.status !== 'active') return;
    const currentSel = await window.sovereign?.workspaces?.getSelection();
    if (!currentSel) return;
    const result = await window.sovereign?.workspaces?.setSelection({
      active_project_id: selectedProjectId,
      active_workspace_id: workspaceId,
      expected_revision: currentSel.revision,
    });
    if (result && !result.conflict) {
      setSelectedWorkspaceId(workspaceId);
      setAnnouncement(`${ws.name} is now the active workspace.`);
      refresh();
    }
  }, [selectedProjectId, workspaces, refresh]);

  const handleSearch = useCallback(() => {
    loadProjects(statusFilter || undefined);
  }, [loadProjects, statusFilter]);

  return (
    <section aria-labelledby="workspaces-heading" data-sov-page="workspaces">
      <AccessibilityLiveRegion id="workspaces-announcer" message={announcement} />

      <h2 id="workspaces-heading" style={{ fontSize: 'var(--sov-font-size-600)', fontWeight: 'var(--sov-font-weight-bold)', color: 'var(--sov-color-text-primary)', margin: '0 0 var(--sov-space-4)' }}>
        Workspaces
      </h2>

      <Stack gap={6}>
        {/* Search and filter */}
        <section aria-labelledby="search-heading">
          <h3 id="search-heading" className="visually-hidden">Search and Filter</h3>
          <div style={{ display: 'flex', gap: 'var(--sov-space-3)', flexWrap: 'wrap', alignItems: 'flex-end' }}>
            <div>
              <label htmlFor="project-search" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
                Search projects
              </label>
              <input
                id="project-search"
                type="search"
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleSearch()}
                maxLength={120}
                style={{ padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-200)' }}
              />
            </div>
            <div>
              <label htmlFor="status-filter" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
                Status
              </label>
              <select
                id="status-filter"
                value={statusFilter}
                onChange={e => setStatusFilter(e.target.value as 'active' | 'archived' | '')}
                style={{ padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-200)' }}
              >
                <option value="active">Active</option>
                <option value="archived">Archived</option>
                <option value="">All</option>
              </select>
            </div>
            <Button variant="ghost" size="sm" onClick={handleSearch}>Search</Button>
            <Button variant="ghost" size="sm" onClick={refresh} aria-label="Refresh project list">Refresh</Button>
          </div>
        </section>

        {/* Projects */}
        <section aria-labelledby="projects-section-heading">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 'var(--sov-space-3)' }}>
            <h3 id="projects-section-heading" style={{ margin: 0, fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
              Projects
            </h3>
            <Button variant="ghost" size="sm" onClick={() => setShowProjectForm(!showProjectForm)}>
              {showProjectForm ? 'Cancel' : '+ New Project'}
            </Button>
          </div>

          {showProjectForm && (
            <ProjectForm
              onCreated={(id) => {
                setShowProjectForm(false);
                setAnnouncement('Project created.');
                refresh();
                setSelectedProjectId(id);
              }}
              onCancel={() => setShowProjectForm(false)}
            />
          )}

          <ProjectListPanel
            projects={projects}
            selectedId={selectedProjectId}
            onSelect={handleProjectSelect}
          />
        </section>

        {/* Selected project detail */}
        {selectedProject && (
          <ProjectDetailPanel
            project={selectedProject}
            onArchived={() => { refresh(); setSelectedProjectId(null); setAnnouncement('Project archived.'); }}
          />
        )}

        {/* Workspaces for selected project */}
        {selectedProjectId && (
          <section aria-labelledby="workspaces-section-heading">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 'var(--sov-space-3)' }}>
              <h3 id="workspaces-section-heading" style={{ margin: 0, fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
                Workspaces
              </h3>
              {selectedProject?.status === 'active' && (
                <Button variant="ghost" size="sm" onClick={() => setShowWorkspaceForm(!showWorkspaceForm)}>
                  {showWorkspaceForm ? 'Cancel' : '+ New Workspace'}
                </Button>
              )}
            </div>

            {showWorkspaceForm && (
              <WorkspaceForm
                projectId={selectedProjectId}
                onCreated={(id) => {
                  setShowWorkspaceForm(false);
                  setAnnouncement('Workspace created.');
                  loadWorkspaces(selectedProjectId, statusFilter || undefined);
                  setSelectedWorkspaceId(id);
                }}
                onCancel={() => setShowWorkspaceForm(false)}
              />
            )}

            <WorkspaceListPanel
              workspaces={workspaces}
              selectedId={selectedWorkspaceId}
              onSelect={(id) => setSelectedWorkspaceId(id)}
            />
          </section>
        )}

        {/* Selected workspace detail */}
        {selectedWorkspace && (
          <WorkspaceDetailPanel
            workspace={selectedWorkspace}
            isSelected={selection?.active_workspace_id === selectedWorkspace.workspace_id}
            onSelect={() => { void handleWorkspaceSelect(selectedWorkspace.workspace_id); }}
            onArchived={() => {
              loadWorkspaces(selectedProjectId!, statusFilter || undefined);
              setSelectedWorkspaceId(null);
              setAnnouncement('Workspace archived.');
            }}
          />
        )}
      </Stack>
    </section>
  );
}

export function WorkspacesPage(): ReactElement {
  return (
    <WorkspaceProvider>
      <WorkspacesContent />
    </WorkspaceProvider>
  );
}
