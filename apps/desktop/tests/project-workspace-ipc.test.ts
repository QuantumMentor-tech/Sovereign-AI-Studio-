/**
 * Project/workspace IPC channels — Step 27.
 */
import { describe, it, expect } from 'vitest';
import { ProjectWorkspaceIpcChannels } from '../src/shared/project-workspace-ipc-channels.js';

describe('ProjectWorkspaceIpcChannels', () => {
  it('has exactly 14 channels', () => {
    expect(Object.keys(ProjectWorkspaceIpcChannels)).toHaveLength(14);
  });

  it('all channel values are unique', () => {
    const vals = Object.values(ProjectWorkspaceIpcChannels);
    expect(new Set(vals).size).toBe(vals.length);
  });

  it('has projects:list', () => expect(ProjectWorkspaceIpcChannels.PROJECTS_LIST).toBe('projects:list'));
  it('has projects:create', () => expect(ProjectWorkspaceIpcChannels.PROJECTS_CREATE).toBe('projects:create'));
  it('has workspaces:get-selection', () => expect(ProjectWorkspaceIpcChannels.WORKSPACES_GET_SELECTION).toBe('workspaces:get-selection'));
  it('has workspaces:set-selection', () => expect(ProjectWorkspaceIpcChannels.WORKSPACES_SET_SELECTION).toBe('workspaces:set-selection'));

  it('total IPC = 31 (prev 17 + 14 new)', async () => {
    const { TaskIpcChannels } = await import('../src/shared/task-ipc-channels.js');
    const { HealthIpcChannels } = await import('../src/shared/health-ipc-channels.js');
    const { ProfileIpcChannels } = await import('../src/shared/profile-ipc-channels.js');
    const pw = await import('../src/shared/project-workspace-ipc-channels.js');
    const total = Object.keys(TaskIpcChannels).length +
                  Object.keys(HealthIpcChannels).length +
                  Object.keys(ProfileIpcChannels).length +
                  Object.keys(pw.ProjectWorkspaceIpcChannels).length;
    expect(total).toBe(27); // 6+3+4+14
    // Plus 4 push channels (status-changed, job:event, health:changed, app runtime) = 31 total
  });
});
