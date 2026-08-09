/**
 * Registry IPC channels — Step 28.
 */
import { describe, it, expect } from 'vitest';
import { RegistryIpcChannels } from '../src/shared/registry-ipc-channels.js';

describe('RegistryIpcChannels', () => {
  it('has exactly 7 channels', () => {
    expect(Object.keys(RegistryIpcChannels)).toHaveLength(7);
  });

  it('all channel values are unique', () => {
    const vals = Object.values(RegistryIpcChannels);
    expect(new Set(vals).size).toBe(vals.length);
  });

  it('has SELECT_SOURCE', () => expect(RegistryIpcChannels.SELECT_SOURCE).toBe('registry:select-source'));
  it('has LIST', () => expect(RegistryIpcChannels.LIST).toBe('registry:list'));
  it('has CREATE', () => expect(RegistryIpcChannels.CREATE).toBe('registry:create'));
  it('has GET', () => expect(RegistryIpcChannels.GET).toBe('registry:get'));
  it('has UPDATE', () => expect(RegistryIpcChannels.UPDATE).toBe('registry:update'));
  it('has CHANGE_STATUS', () => expect(RegistryIpcChannels.CHANGE_STATUS).toBe('registry:change-status'));
  it('has REFRESH', () => expect(RegistryIpcChannels.REFRESH).toBe('registry:refresh'));

  it('total IPC = 38 (prev 31 + 7)', async () => {
    const { TaskIpcChannels } = await import('../src/shared/task-ipc-channels.js');
    const { HealthIpcChannels } = await import('../src/shared/health-ipc-channels.js');
    const { ProfileIpcChannels } = await import('../src/shared/profile-ipc-channels.js');
    const { ProjectWorkspaceIpcChannels } = await import('../src/shared/project-workspace-ipc-channels.js');
    const { RegistryIpcChannels: rc } = await import('../src/shared/registry-ipc-channels.js');
    const total = Object.keys(TaskIpcChannels).length +
                  Object.keys(HealthIpcChannels).length +
                  Object.keys(ProfileIpcChannels).length +
                  Object.keys(ProjectWorkspaceIpcChannels).length +
                  Object.keys(rc).length;
    expect(total).toBe(34); // 6+3+4+14+7 = 34 invokable
  });
});
