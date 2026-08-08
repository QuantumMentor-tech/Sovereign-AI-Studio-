/**
 * Project and workspace IPC channel constants — Step 27.
 * 14 approved operations split across 14 dedicated channels.
 * Step 26 count: 17. Step 27 adds: 14. Final: 31.
 */
export const ProjectWorkspaceIpcChannels = {
  // Projects (6)
  PROJECTS_LIST:    'projects:list',
  PROJECTS_CREATE:  'projects:create',
  PROJECTS_GET:     'projects:get',
  PROJECTS_UPDATE:  'projects:update',
  PROJECTS_ARCHIVE: 'projects:archive',
  PROJECTS_RESTORE: 'projects:restore',
  // Workspaces (6)
  WORKSPACES_LIST:    'workspaces:list',
  WORKSPACES_CREATE:  'workspaces:create',
  WORKSPACES_GET:     'workspaces:get',
  WORKSPACES_UPDATE:  'workspaces:update',
  WORKSPACES_ARCHIVE: 'workspaces:archive',
  WORKSPACES_RESTORE: 'workspaces:restore',
  // Selection (2)
  WORKSPACES_GET_SELECTION: 'workspaces:get-selection',
  WORKSPACES_SET_SELECTION: 'workspaces:set-selection',
} as const;

export type ProjectWorkspaceIpcChannelValue =
  typeof ProjectWorkspaceIpcChannels[keyof typeof ProjectWorkspaceIpcChannels];
